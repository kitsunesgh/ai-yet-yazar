"""ClaudeUretici'nin API isteğini doğru kurduğunu ve yanıtları doğru işlediğini sınar (ağ yok)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from whus.config import PROJE_KOKU
from whus.models import Bolum, BolumAdi
from whus.uretici import FALLBACK_BETA, ClaudeUretici, UretimHatasi

from .conftest import ORNEK_AYETLER


class SahteMesajlar:
    def __init__(self, yanit: SimpleNamespace) -> None:
        self.yanit = yanit
        self.parametreler: dict | None = None

    def create(self, **kwargs):
        self.parametreler = kwargs
        return self.yanit


def _istemci(stop_reason: str = "end_turn", metin: str | None = None, stop_details=None):
    icerik = [SimpleNamespace(type="thinking", thinking="")]
    if metin is not None:
        icerik.append(SimpleNamespace(type="text", text=metin))
    mesajlar = SahteMesajlar(SimpleNamespace(stop_reason=stop_reason, stop_details=stop_details, content=icerik))
    return SimpleNamespace(beta=SimpleNamespace(messages=mesajlar)), mesajlar


def _uretici(client) -> ClaudeUretici:
    return ClaudeUretici("claude-opus-5-5", "high", PROJE_KOKU / "prompts" / "whus_sistem.md", client=client)


BOLUM = Bolum(no=1, ad=BolumAdi(arapca="الزَّمَن", turkce="Zaman", ingilizce="Time"), tema="Zaman")


def test_ayet_istegi_dogru_kurulur_ve_cozulur() -> None:
    veri = {"ayetler": [a.model_dump() for a in ORNEK_AYETLER[:2]]}
    client, mesajlar = _istemci(metin=json.dumps(veri, ensure_ascii=False))

    ayetler = _uretici(client).ayet_olustur(BOLUM, "sabır", 2, [], [])

    assert [a.turkce for a in ayetler] == [ORNEK_AYETLER[0].turkce, ORNEK_AYETLER[1].turkce]
    p = mesajlar.parametreler
    assert p["model"] == "claude-opus-5-5"
    assert p["betas"] == [FALLBACK_BETA] and p["fallbacks"] == "default"
    assert p["output_config"]["effort"] == "high"
    assert p["output_config"]["format"]["type"] == "json_schema"
    assert "Whus" in p["system"] and "<!--" not in p["system"]
    assert "<konu>sabır</konu>" in p["messages"][0]["content"]


def test_fazla_ayet_kirpilir() -> None:
    veri = {"ayetler": [a.model_dump() for a in ORNEK_AYETLER]}
    client, _ = _istemci(metin=json.dumps(veri))
    assert len(_uretici(client).ayet_olustur(BOLUM, "sabır", 1, [], [])) == 1


def test_ret_uretim_hatasi_verir() -> None:
    client, _ = _istemci(stop_reason="refusal", stop_details=SimpleNamespace(explanation="politika"))
    with pytest.raises(UretimHatasi, match="reddetti"):
        _uretici(client).ayet_olustur(BOLUM, "sabır", 1, [], [])


def test_bozuk_json_uretim_hatasi_verir() -> None:
    client, _ = _istemci(metin="{bozuk")
    with pytest.raises(UretimHatasi, match="JSON"):
        _uretici(client).bolum_olustur(None, [])


def test_eksik_alan_uretim_hatasi_verir() -> None:
    client, _ = _istemci(metin=json.dumps({"ayetler": [{"arapca": "x"}]}))
    with pytest.raises(UretimHatasi, match="biçimde"):
        _uretici(client).ayet_olustur(BOLUM, "sabır", 1, [], [])
