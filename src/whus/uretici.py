"""Bölüm ve ayet üretimi: Claude veya DeepSeek."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol

import anthropic
import openai
from pydantic import ValidationError

from . import istemler
from .models import Ayet, AyetMetni, Bolum, BolumTaslak

if TYPE_CHECKING:
    from .config import Ayarlar

FALLBACK_BETA = "server-side-fallback-2026-07-01"
MAX_TOKENS = 16000


class UretimHatasi(Exception):
    """Model geçerli bir çıktı üretemediğinde (ret, yarım kalma, bozuk JSON)."""


class Uretici(Protocol):
    def bolum_olustur(self, tema: str | None, mevcut: list[Bolum]) -> BolumTaslak: ...

    def ayet_olustur(
        self, bolum: Bolum, konu: str, adet: int, bolum_ayetleri: list[Ayet], ilgili: list[Ayet]
    ) -> list[AyetMetni]: ...

    def ayet_duzenle(
        self,
        bolum: Bolum,
        konu: str,
        taslak: AyetMetni,
        yonerge: str | None,
        bolum_ayetleri: list[Ayet],
        ilgili: list[Ayet],
    ) -> AyetMetni: ...

    def sureye_cevir(
        self,
        metin: str,
        agiz: str,
        adet: int,
        mevcut_bolumler: list[Bolum],
        hedef_bolum: Bolum | None,
        bolum_ayetleri: list[Ayet],
        konu: str | None = None,
    ) -> tuple[BolumTaslak | None, list[AyetMetni]]: ...


class TemelUretici(ABC):
    """Sağlayıcıdan bağımsız kısım: istemleri kurar, JSON çıktıyı doğrular.

    Alt sınıflar yalnızca `_cagir` yöntemini uygular: istemi modele gönderip
    şemaya uyan bir JSON nesnesi döndürür.
    """

    def __init__(self, sistem_istemi_yolu: Path, koken_yolu: Path | None = None) -> None:
        self.sistem_istemi_yolu = sistem_istemi_yolu
        self.koken_yolu = koken_yolu

    def _sistem(self) -> str:
        return istemler.sistem_istemi(self.sistem_istemi_yolu, self.koken_yolu)

    def _cevir_sistemi(self) -> str:
        return istemler.cevir_sistem_istemi(self.sistem_istemi_yolu, self.koken_yolu)

    @abstractmethod
    def _cagir(
        self,
        istek: str,
        sema: dict[str, Any],
        ornek: dict[str, Any],
        sistem_metni: str | None = None,
    ) -> dict[str, Any]: ...

    def bolum_olustur(self, tema: str | None, mevcut: list[Bolum]) -> BolumTaslak:
        veri = self._cagir(istemler.bolum_istemi(tema, mevcut), istemler.BOLUM_SEMASI, istemler.BOLUM_ORNEGI)
        try:
            return BolumTaslak.model_validate(veri)
        except ValidationError as hata:
            raise UretimHatasi(f"Bölüm çıktısı beklenen biçimde değil: {hata}") from hata

    def ayet_olustur(
        self, bolum: Bolum, konu: str, adet: int, bolum_ayetleri: list[Ayet], ilgili: list[Ayet]
    ) -> list[AyetMetni]:
        istek = istemler.ayet_istemi(bolum, konu, adet, bolum_ayetleri, ilgili)
        veri = self._cagir(istek, istemler.AYETLER_SEMASI, istemler.AYETLER_ORNEGI)
        try:
            ayetler = [AyetMetni.model_validate(a) for a in veri["ayetler"]]
        except (KeyError, TypeError, ValidationError) as hata:
            raise UretimHatasi(f"Ayet çıktısı beklenen biçimde değil: {hata}") from hata
        if not ayetler:
            raise UretimHatasi("Model hiç ayet döndürmedi.")
        return ayetler[:adet]

    def ayet_duzenle(
        self,
        bolum: Bolum,
        konu: str,
        taslak: AyetMetni,
        yonerge: str | None,
        bolum_ayetleri: list[Ayet],
        ilgili: list[Ayet],
    ) -> AyetMetni:
        istek = istemler.ayet_duzenle_istemi(
            bolum,
            konu,
            taslak.arapca,
            taslak.okunus,
            taslak.turkce,
            taslak.ingilizce,
            yonerge,
            bolum_ayetleri,
            ilgili,
        )
        veri = self._cagir(istek, istemler.AYET_METNI_SEMASI, istemler.AYET_ORNEGI)
        try:
            return AyetMetni.model_validate(veri)
        except ValidationError as hata:
            raise UretimHatasi(f"Düzenlenen ayet çıktısı beklenen biçimde değil: {hata}") from hata

    def sureye_cevir(
        self,
        metin: str,
        agiz: str,
        adet: int,
        mevcut_bolumler: list[Bolum],
        hedef_bolum: Bolum | None,
        bolum_ayetleri: list[Ayet],
        konu: str | None = None,
    ) -> tuple[BolumTaslak | None, list[AyetMetni]]:
        istek = istemler.metin_cevir_istemi(
            metin, agiz, adet, mevcut_bolumler, hedef_bolum, bolum_ayetleri, konu=konu
        )
        sistem = self._cevir_sistemi()
        if hedef_bolum is None:
            veri = self._cagir(istek, istemler.SURE_CEVIR_SEMASI, istemler.SURE_CEVIR_ORNEGI, sistem_metni=sistem)
            try:
                bolum_taslak = BolumTaslak.model_validate({"ad": veri["ad"], "tema": veri["tema"]})
                ayetler = [AyetMetni.model_validate(a) for a in veri["ayetler"]]
            except (KeyError, TypeError, ValidationError) as hata:
                raise UretimHatasi(f"Sure çeviri çıktısı beklenen biçimde değil: {hata}") from hata
        else:
            bolum_taslak = None
            veri = self._cagir(istek, istemler.AYETLER_SEMASI, istemler.AYETLER_ORNEGI, sistem_metni=sistem)
            try:
                ayetler = [AyetMetni.model_validate(a) for a in veri["ayetler"]]
            except (KeyError, TypeError, ValidationError) as hata:
                raise UretimHatasi(f"Ayet çeviri çıktısı beklenen biçimde değil: {hata}") from hata
        if not ayetler:
            raise UretimHatasi("Model hiç ayet döndürmedi.")
        return bolum_taslak, ayetler[:adet]

    @staticmethod
    def _json_coz(metin: str) -> dict[str, Any]:
        try:
            veri = json.loads(metin)
        except json.JSONDecodeError as hata:
            raise UretimHatasi(f"Model geçersiz JSON döndürdü: {hata}") from hata
        if not isinstance(veri, dict):
            raise UretimHatasi("Model JSON nesnesi yerine başka bir değer döndürdü.")
        return veri


class ClaudeUretici(TemelUretici):
    """Claude API ile üretim.

    Yapılandırılmış çıktı (JSON şeması) kullanır; yanıt şemaya uymak zorundadır.
    Sunucu taraflı yedek model (fallbacks) açıktır: bir istek reddedilirse API
    aynı isteği uygun bir yedek modelle yeniden dener.
    """

    def __init__(
        self,
        model: str,
        effort: str,
        sistem_istemi_yolu: Path,
        client: anthropic.Anthropic | None = None,
        koken_yolu: Path | None = None,
    ) -> None:
        super().__init__(sistem_istemi_yolu, koken_yolu)
        self.model = model
        self.effort = effort
        self._client = client

    @property
    def client(self) -> anthropic.Anthropic:
        # Kimlik bilgisi yalnızca ilk üretimde gerekir; API onsuz da açılabilir.
        if self._client is None:
            self._client = anthropic.Anthropic()
        return self._client

    def _cagir(
        self,
        istek: str,
        sema: dict[str, Any],
        ornek: dict[str, Any],
        sistem_metni: str | None = None,
    ) -> dict[str, Any]:
        try:
            response = self.client.beta.messages.create(
                model=self.model,
                max_tokens=MAX_TOKENS,
                betas=[FALLBACK_BETA],
                fallbacks="default",
                system=sistem_metni if sistem_metni is not None else self._sistem(),
                output_config={
                    "effort": self.effort,
                    "format": {"type": "json_schema", "schema": sema},
                },
                messages=[{"role": "user", "content": istek}],
            )
        except TypeError as hata:
            if "authentication method" in str(hata).lower():
                raise anthropic.AnthropicError(
                    "Claude API anahtarı bulunamadı (.env dosyasında ANTHROPIC_API_KEY tanımlayın veya WHUS_SAGLAYICI=deepseek kullanın)"
                ) from hata
            raise

        if response.stop_reason == "refusal":
            aciklama = getattr(response.stop_details, "explanation", None) if response.stop_details else None
            raise UretimHatasi(f"Model bu isteği reddetti. {aciklama or ''}".strip())
        if response.stop_reason == "max_tokens":
            raise UretimHatasi("Yanıt uzunluk sınırında kesildi; daha az ayet isteyin.")

        metinler = [blok.text for blok in response.content if blok.type == "text"]
        if not metinler:
            raise UretimHatasi("Model metin yanıtı döndürmedi.")
        return self._json_coz(metinler[-1])


class DeepSeekUretici(TemelUretici):
    """DeepSeek API ile üretim (OpenAI uyumlu uç nokta).

    DeepSeek şemaya kesin bağlı çıktı sunmaz; yalnızca JSON modu vardır. Bu yüzden
    şema ve örnek sistem istemine eklenir, gelen JSON burada doğrulanır. DeepSeek
    JSON modunda ara sıra boş içerik döndürebildiği için bir kez yeniden denenir.
    """

    VARSAYILAN_URL = "https://api.deepseek.com"
    BOS_YANIT_DENEMESI = 2

    def __init__(
        self,
        model: str,
        sistem_istemi_yolu: Path,
        api_anahtari: str | None = None,
        base_url: str = VARSAYILAN_URL,
        client: openai.OpenAI | None = None,
        koken_yolu: Path | None = None,
    ) -> None:
        super().__init__(sistem_istemi_yolu, koken_yolu)
        self.model = model
        self.api_anahtari = api_anahtari
        self.base_url = base_url
        self._client = client

    @property
    def client(self) -> openai.OpenAI:
        if self._client is None:
            if not self.api_anahtari:
                raise openai.OpenAIError("DEEPSEEK_API_KEY ayarlı değil")
            self._client = openai.OpenAI(api_key=self.api_anahtari, base_url=self.base_url)
        return self._client

    def _cagir(
        self,
        istek: str,
        sema: dict[str, Any],
        ornek: dict[str, Any],
        sistem_metni: str | None = None,
    ) -> dict[str, Any]:
        taban = sistem_metni if sistem_metni is not None else self._sistem()
        sistem = taban + istemler.json_bicim_talimati(sema, ornek)
        mesajlar = [
            {"role": "system", "content": sistem},
            {"role": "user", "content": istek},
        ]

        for _ in range(self.BOS_YANIT_DENEMESI):
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=MAX_TOKENS,
                response_format={"type": "json_object"},
                messages=mesajlar,
            )
            secim = response.choices[0]
            if secim.finish_reason == "length":
                raise UretimHatasi("Yanıt uzunluk sınırında kesildi; daha az ayet isteyin.")
            if secim.finish_reason == "content_filter":
                raise UretimHatasi("Model bu isteği içerik filtresi nedeniyle reddetti.")
            icerik = (secim.message.content or "").strip()
            if icerik:
                return self._json_coz(icerik)

        raise UretimHatasi("Model boş yanıt döndürdü; tekrar deneyin.")


def uretici_olustur(ayarlar: Ayarlar) -> TemelUretici:
    """Ayarlardaki sağlayıcıya göre üreticiyi kurar."""
    if ayarlar.saglayici == "deepseek":
        return DeepSeekUretici(
            ayarlar.model,
            ayarlar.sistem_istemi_yolu,
            api_anahtari=ayarlar.deepseek_api_anahtari,
            base_url=ayarlar.deepseek_url,
            koken_yolu=ayarlar.koken_yolu,
        )
    return ClaudeUretici(ayarlar.model, ayarlar.effort, ayarlar.sistem_istemi_yolu, koken_yolu=ayarlar.koken_yolu)
