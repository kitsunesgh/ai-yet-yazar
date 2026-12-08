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
    assert "Araştırmalar" in yanit.text
    assert "xpanny" in yanit.text


def test_ana_sayfa_karakter_rehberi_ve_arastirma_duzeni(istemci: TestClient) -> None:
    metin = istemci.get("/").text
    assert 'id="karakter-ara"' in metin
    assert 'id="karakterler"' in metin
    for ad in ("Nareya", "Melkor", "Odsius", "Sera", "Mina", "Darek", "Varis", "Bera", "Zevran", "Kül Kulak", "Talin"):
        assert ad in metin
    assert 'id="arastirma-icindekiler"' in metin
    assert 'id="arastirma-ilerleme"' in metin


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


def _onayli_ayet(istemci: TestClient) -> None:
    assert istemci.post("/bolumler", json={"tema": "zaman"}).status_code == 201
    ayet_id = istemci.post("/bolumler/1/ayetler", json={"konu": "sabır", "adet": 1}).json()["uretilen"][0]["id"]
    assert istemci.post(f"/taslaklar/{ayet_id}/onayla").status_code == 200


def _metin_siniflari(svg: str) -> dict[str, str]:
    """Kart metnini CSS sınıfına göre toplar."""
    ns = "{http://www.w3.org/2000/svg}"
    siniflar: dict[str, str] = {}
    for el in ET.fromstring(svg).iter(f"{ns}text"):
        siniflar[el.get("class", "")] = siniflar.get(el.get("class", ""), "") + " " + (el.text or "")
    return siniflar


def test_ayet_karti_dil_secimi(istemci: TestClient) -> None:
    _onayli_ayet(istemci)
    yanit = istemci.get("/ayetler/1/1/kart.svg", params={"diller": "turkce,ingilizce"})
    assert yanit.status_code == 200
    assert "Işık gölgeye yolunu sormaz." in yanit.text
    assert "Light does not ask the shadow" in yanit.text
    assert "النُّورُ" not in yanit.text
    assert "en-nûru" not in yanit.text


def test_ayet_karti_ana_dil_buyuk_ve_ustte(istemci: TestClient) -> None:
    _onayli_ayet(istemci)
    yanit = istemci.get("/ayetler/1/1/kart.svg", params={"ana": "ingilizce"})
    assert yanit.status_code == 200
    siniflar = _metin_siniflari(yanit.text)
    assert "Light does not ask" in siniflar["ana-metin"]
    assert "Işık gölgeye" in siniflar["turkce"]
    # Ana dil, diğer bütün biçimlerden önce gelir.
    assert yanit.text.index("Light does not ask") < yanit.text.index("النُّورُ")

    # Varsayılan: Arapça ana dil, okunuş hemen altında.
    varsayilan = _metin_siniflari(istemci.get("/ayetler/1/1/kart.svg").text)
    assert "النُّورُ" in varsayilan["ana-arapca"]
    assert "en-nûru" in varsayilan["okunus"]


def test_ayet_karti_secilmeyen_ana_dil_ilk_secilene_duser(istemci: TestClient) -> None:
    _onayli_ayet(istemci)
    yanit = istemci.get("/ayetler/1/1/kart.svg", params={"diller": "okunus,turkce", "ana": "arapca"})
    assert yanit.status_code == 200
    assert "en-nûru" in _metin_siniflari(yanit.text)["ana-okunus"]


def test_ayet_karti_gecersiz_dil_422(istemci: TestClient) -> None:
    _onayli_ayet(istemci)
    assert istemci.get("/ayetler/1/1/kart.svg", params={"diller": "latince"}).status_code == 422
    assert istemci.get("/ayetler/1/1/kart.svg", params={"diller": ""}).status_code == 422
    assert istemci.get("/ayetler/1/1/kart.svg", params={"ana": "latince"}).status_code == 422


def test_ana_sayfa_kart_dil_secicisi(istemci: TestClient) -> None:
    metin = istemci.get("/").text
    assert 'id="kart-diller"' in metin
    assert 'id="kart-ana"' in metin
    assert "whus_kart_ayar" in metin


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
