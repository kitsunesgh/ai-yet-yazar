"""Ortam değişkenlerinden okunan ayarlar."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJE_KOKU = Path(__file__).resolve().parents[2]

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


def _yol(deger: str) -> Path:
    yol = Path(deger)
    return yol if yol.is_absolute() else PROJE_KOKU / yol


def ayarlari_yukle() -> Ayarlar:
    load_dotenv(PROJE_KOKU / ".env")
    effort = os.getenv("WHUS_EFFORT", "high")
    if effort not in EFFORT_DEGERLERI:
        raise ValueError(f"WHUS_EFFORT geçersiz: {effort!r}. Şunlardan biri olmalı: {sorted(EFFORT_DEGERLERI)}")
    return Ayarlar(
        model=os.getenv("WHUS_MODEL", "claude-opus-5-5"),
        effort=effort,
        kanon_yolu=_yol(os.getenv("WHUS_KANON_YOLU", "data/kanon.json")),
        sistem_istemi_yolu=_yol(os.getenv("WHUS_SISTEM_ISTEMI", "prompts/whus_sistem.md")),
        api_anahtari=os.getenv("WHUS_API_ANAHTARI") or None,
        host=os.getenv("WHUS_HOST", "127.0.0.1"),
        port=int(os.getenv("WHUS_PORT", "8000")),
    )
