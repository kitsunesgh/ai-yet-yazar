"""Ortam değişkenlerinden okunan ayarlar."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJE_KOKU = Path(__file__).resolve().parents[2]

SAGLAYICILAR = {"claude", "deepseek"}
VARSAYILAN_MODELLER = {"claude": "claude-opus-5-5", "deepseek": "deepseek-flash"}
EFFORT_DEGERLERI = {"low", "medium", "high", "xhigh", "max"}


@dataclass(frozen=True)
class Ayarlar:
    model: str
    effort: str
    kanon_yolu: Path
    sistem_istemi_yolu: Path
    api_anahtari: str | None
    host: str
    port: int
    saglayici: str = "claude"
    deepseek_api_anahtari: str | None = None
    deepseek_url: str = "https://api.deepseek.com"
    koken_yolu: Path | None = None
    sohbet_dakika_siniri: int = 12


def _yol(deger: str) -> Path:
    yol = Path(deger)
    return yol if yol.is_absolute() else PROJE_KOKU / yol


def ayarlari_yukle() -> Ayarlar:
    load_dotenv(PROJE_KOKU / ".env")

    saglayici = os.getenv("WHUS_SAGLAYICI", "claude").strip().lower()
    if saglayici not in SAGLAYICILAR:
        raise ValueError(f"WHUS_SAGLAYICI geçersiz: {saglayici!r}. Şunlardan biri olmalı: {sorted(SAGLAYICILAR)}")

    effort = os.getenv("WHUS_EFFORT", "high")
    if effort not in EFFORT_DEGERLERI:
        raise ValueError(f"WHUS_EFFORT geçersiz: {effort!r}. Şunlardan biri olmalı: {sorted(EFFORT_DEGERLERI)}")

    return Ayarlar(
        model=os.getenv("WHUS_MODEL") or VARSAYILAN_MODELLER[saglayici],
        effort=effort,
        kanon_yolu=_yol(os.getenv("WHUS_KANON_YOLU", "data/kanon.json")),
        sistem_istemi_yolu=_yol(os.getenv("WHUS_SISTEM_ISTEMI", "prompts/whus_sistem.md")),
        api_anahtari=os.getenv("WHUS_API_ANAHTARI") or None,
        host=os.getenv("WHUS_HOST", "127.0.0.1"),
        port=int(os.getenv("WHUS_PORT", "8000")),
        saglayici=saglayici,
        deepseek_api_anahtari=os.getenv("DEEPSEEK_API_KEY") or None,
        deepseek_url=os.getenv("WHUS_DEEPSEEK_URL", "https://api.deepseek.com"),
        koken_yolu=_yol(os.getenv("WHUS_KOKEN", "prompts/whus_koken.md")),
        sohbet_dakika_siniri=int(os.getenv("WHUS_SOHBET_DAKIKA_SINIRI", "12")),
    )
