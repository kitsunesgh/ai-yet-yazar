"""Claude API ile bölüm ve ayet üretimi."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol

import anthropic
from pydantic import ValidationError

from . import istemler
from .models import Ayet, AyetMetni, Bolum, BolumTaslak

FALLBACK_BETA = "server-side-fallback-2026-07-01"


class UretimHatasi(Exception):
    """Model geçerli bir çıktı üretemediğinde (ret, yarım kalma, bozuk JSON)."""


class Uretici(Protocol):
    def bolum_olustur(self, tema: str | None, mevcut: list[Bolum]) -> BolumTaslak: ...

    def ayet_olustur(
        self, bolum: Bolum, konu: str, adet: int, bolum_ayetleri: list[Ayet], ilgili: list[Ayet]
    ) -> list[AyetMetni]: ...


class ClaudeUretici:
    """Whus'un sesini Claude API üzerinden üretir.

    Yapılandırılmış çıktı (JSON şeması) kullanır; böylece her yanıt doğrudan
    doğrulanabilir alanlar halinde gelir. Sunucu taraflı yedek model (fallbacks)
    açıktır: bir istek güvenlik nedeniyle reddedilirse API aynı isteği uygun bir
    yedek modelle yeniden dener.
    """

    def __init__(
        self,
        model: str,
        effort: str,
        sistem_istemi_yolu: Path,
        client: anthropic.Anthropic | None = None,
    ) -> None:
        self.model = model
        self.effort = effort
        self.sistem_istemi_yolu = sistem_istemi_yolu
        self._client = client

    @property
    def client(self) -> anthropic.Anthropic:
        # Kimlik bilgisi yalnızca ilk üretimde gerekir; API onsuz da açılabilir.
        if self._client is None:
            self._client = anthropic.Anthropic()
        return self._client

    def _cagir(self, istek: str, sema: dict[str, Any]) -> dict[str, Any]:
        response = self.client.beta.messages.create(
            model=self.model,
            max_tokens=16000,
            betas=[FALLBACK_BETA],
            fallbacks="default",
            system=istemler.sistem_istemi(self.sistem_istemi_yolu),
            output_config={
                "effort": self.effort,
                "format": {"type": "json_schema", "schema": sema},
            },
            messages=[{"role": "user", "content": istek}],
        )

        if response.stop_reason == "refusal":
            aciklama = getattr(response.stop_details, "explanation", None) if response.stop_details else None
            raise UretimHatasi(f"Model bu isteği reddetti. {aciklama or ''}".strip())
        if response.stop_reason == "max_tokens":
            raise UretimHatasi("Yanıt uzunluk sınırında kesildi; daha az ayet isteyin.")

        metinler = [blok.text for blok in response.content if blok.type == "text"]
        if not metinler:
            raise UretimHatasi("Model metin yanıtı döndürmedi.")
        try:
            return json.loads(metinler[-1])
        except json.JSONDecodeError as hata:
            raise UretimHatasi(f"Model geçersiz JSON döndürdü: {hata}") from hata

    def bolum_olustur(self, tema: str | None, mevcut: list[Bolum]) -> BolumTaslak:
        veri = self._cagir(istemler.bolum_istemi(tema, mevcut), istemler.BOLUM_SEMASI)
        try:
            return BolumTaslak.model_validate(veri)
        except ValidationError as hata:
            raise UretimHatasi(f"Bölüm çıktısı beklenen biçimde değil: {hata}") from hata

    def ayet_olustur(
        self, bolum: Bolum, konu: str, adet: int, bolum_ayetleri: list[Ayet], ilgili: list[Ayet]
    ) -> list[AyetMetni]:
        istek = istemler.ayet_istemi(bolum, konu, adet, bolum_ayetleri, ilgili)
        veri = self._cagir(istek, istemler.AYETLER_SEMASI)
        try:
            ayetler = [AyetMetni.model_validate(a) for a in veri["ayetler"]]
        except (KeyError, TypeError, ValidationError) as hata:
            raise UretimHatasi(f"Ayet çıktısı beklenen biçimde değil: {hata}") from hata
        if not ayetler:
            raise UretimHatasi("Model hiç ayet döndürmedi.")
        return ayetler[:adet]
