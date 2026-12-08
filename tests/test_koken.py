"""Köken dosyasının istemlere eklenmesi (ağ yok)."""

from __future__ import annotations

import json
from types import SimpleNamespace

from whus import config, istemler
from whus.config import PROJE_KOKU
from whus.models import Bolum, BolumAdi
from whus.uretici import ClaudeUretici, DeepSeekUretici

from .conftest import ORNEK_AYETLER

SISTEM = PROJE_KOKU / "prompts" / "whus_sistem.md"
KOKEN = PROJE_KOKU / "prompts" / "whus_koken.md"
BOLUM = Bolum(no=1, ad=BolumAdi(arapca="الزَّمَن", turkce="Zaman", ingilizce="Time"), tema="Zaman")


def test_koken_sistem_istemine_eklenir() -> None:
    metin = istemler.sistem_istemi(SISTEM, KOKEN)
    assert "<koken>" in metin and "</koken>" in metin
    for ad in ("Sakiyus", "Odsius", "Sepoya", "Tarsius"):
        assert ad in metin
    assert "<!--" not in metin


def test_koken_yoksa_yalnizca_sistem_istemi(tmp_path) -> None:
    assert "<koken>" not in istemler.sistem_istemi(SISTEM)
    assert "<koken>" not in istemler.sistem_istemi(SISTEM, tmp_path / "yok.md")


def test_ayarlar_varsayilan_koken_dosyasini_bulur(monkeypatch) -> None:
    monkeypatch.setattr(config, "load_dotenv", lambda *_: None)
    monkeypatch.delenv("WHUS_KOKEN", raising=False)
    monkeypatch.delenv("WHUS_SAGLAYICI", raising=False)
    assert config.ayarlari_yukle().koken_yolu == KOKEN
    assert KOKEN.exists()


def test_iki_saglayici_da_kokeni_gonderir() -> None:
    veri = json.dumps({"ayetler": [ORNEK_AYETLER[0].model_dump()]}, ensure_ascii=False)

    claude_mesaj = SimpleNamespace(parametreler=None)

    def claude_create(**kw):
        claude_mesaj.parametreler = kw
        return SimpleNamespace(stop_reason="end_turn", stop_details=None, content=[SimpleNamespace(type="text", text=veri)])

    claude = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(create=claude_create)))
    ClaudeUretici("claude-opus-5-5", "high", SISTEM, client=claude, koken_yolu=KOKEN).ayet_olustur(BOLUM, "sabır", 1, [], [])
    assert "Sakiyus" in claude_mesaj.parametreler["system"]

    ds_mesaj = SimpleNamespace(parametreler=None)

    def ds_create(**kw):
        ds_mesaj.parametreler = kw
        secim = SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content=veri))
        return SimpleNamespace(choices=[secim])

    deepseek = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=ds_create)))
    DeepSeekUretici("deepseek-flash", SISTEM, client=deepseek, koken_yolu=KOKEN).ayet_olustur(BOLUM, "sabır", 1, [], [])
    assert "Sakiyus" in ds_mesaj.parametreler["messages"][0]["content"]


def test_kurallar_ucuncu_sahis_ve_whus_adini_ister() -> None:
    metin = istemler.sistem_istemi(SISTEM)
    assert "üçüncü şahısla" in metin
    assert "Rabbi olan Whus" in metin
