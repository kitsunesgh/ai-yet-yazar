from __future__ import annotations

import xml.etree.ElementTree as ET

from fastapi.testclient import TestClient

from whus.api import create_app
from whus.kanon import KanonDeposu
from whus.models import AyetMetni

from .conftest import SahteUretici, ayarlar_olustur


def test_ana_sayfa_sunulur(istemci: TestClient) -> None:
    yanit = istemci.get("/")
    assert yanit.status_code == 200
    assert "text/html" in yanit.headers["content-type"]
    assert "Sakiyus" in yanit.text
    assert "/sakiyus" in yanit.text
    assert "/atolye" in yanit.text


def test_atolye_arayuzu_sunulur(istemci: TestClient) -> None:
    yanit = istemci.get("/atolye")
    assert yanit.status_code == 200
    assert "text/html" in yanit.headers["content-type"]
    assert "WHUS" in yanit.text
    assert "/bolumler" in yanit.text


def test_ayet_karti_svg_gecerli_xml_dondurur(istemci: TestClient) -> None:
    assert istemci.post("/bolumler", json={"tema": "zaman"}).status_code == 201
    uret = istemci.post("/bolumler/1/ayetler", json={"konu": "sabır", "adet": 1}).json()
    ayet_id = uret["uretilen"][0]["id"]
    assert istemci.post(f"/taslaklar/{ayet_id}/onayla").status_code == 200

    yanit = istemci.get("/ayetler/1/1/kart.svg")
    assert yanit.status_code == 200
    assert "image/svg+xml" in yanit.headers["content-type"]
    kok = ET.fromstring(yanit.text)
    assert kok.tag.endswith("svg")
    assert "Whus 1:1" in yanit.text
    assert "Işık gölgeye yolunu sormaz." in yanit.text


def test_ayet_karti_xml_kacisi_yapar(tmp_path) -> None:
    class OzelKarakterUretici(SahteUretici):
        def ayet_olustur(self, bolum, konu, adet, bolum_ayetleri, ilgili):
            return [
                AyetMetni(
                    arapca="النُّورُ <و> الظِّلُّ",
                    okunus="en-nûru & ez-zıllu",
                    turkce='Işık <gölge> & "yol"',
                    ingilizce='Light <shadow> & "way"',
                )
            ]

    ayarlar = ayarlar_olustur(tmp_path)
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu), OzelKarakterUretici()))
    istemci.post("/bolumler", json={"tema": "zaman"})
    ayet_id = istemci.post("/bolumler/1/ayetler", json={"konu": "ışık & yol", "adet": 1}).json()["uretilen"][0]["id"]
    istemci.post(f"/taslaklar/{ayet_id}/onayla")

    yanit = istemci.get("/ayetler/1/1/kart.svg")
    assert yanit.status_code == 200
    ET.fromstring(yanit.text)  # Geçersiz XML olsaydı ParseError fırlatırdı


def test_olmayan_ayet_karti_404(istemci: TestClient) -> None:
    assert istemci.get("/ayetler/9/9/kart.svg").status_code == 404


def test_okunus_uzerinden_arama(istemci: TestClient) -> None:
    istemci.post("/bolumler", json={"tema": "zaman"})
    t = istemci.post("/bolumler/1/ayetler", json={"konu": "sabır", "adet": 1}).json()["uretilen"][0]
    istemci.post(f"/taslaklar/{t['id']}/onayla")
    sonuc = istemci.get("/ayetler/ara", params={"q": "yes'elu"}).json()
    assert len(sonuc) == 1
    assert sonuc[0]["ref"] == "Whus 1:1"


def test_anahtarsiz_claude_503_doner(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_AUTH_TOKEN", raising=False)
    ayarlar = ayarlar_olustur(tmp_path)
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu)))
    yanit = istemci.post("/bolumler", json={"tema": "zaman"})
    assert yanit.status_code == 503
