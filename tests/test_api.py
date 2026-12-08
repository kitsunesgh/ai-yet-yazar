from __future__ import annotations

from fastapi.testclient import TestClient

from whus.api import create_app
from whus.kanon import KanonDeposu

from .conftest import SahteUretici, ayarlar_olustur


def _bolum_ve_ayet(istemci: TestClient, adet: int = 2) -> list[dict]:
    assert istemci.post("/bolumler", json={"tema": "zaman"}).status_code == 201
    yanit = istemci.post("/bolumler/1/ayetler", json={"konu": "sabır", "adet": adet})
    assert yanit.status_code == 201
    return yanit.json()["uretilen"]


def test_saglik(istemci: TestClient) -> None:
    assert istemci.get("/saglik").json()["durum"] == "ok"


def test_bolum_olusturma_ve_numaralandirma(istemci: TestClient) -> None:
    bir = istemci.post("/bolumler", json={}).json()
    iki = istemci.post("/bolumler", json={"tema": "su"}).json()
    assert (bir["no"], iki["no"]) == (1, 2)
    assert iki["ad"] == {"arapca": "الزَّمَن", "turkce": "Zaman", "ingilizce": "Time"}
    assert len(istemci.get("/bolumler").json()) == 2


def test_uretilen_ayet_taslak_olarak_gelir(istemci: TestClient) -> None:
    taslaklar = _bolum_ve_ayet(istemci)
    assert len(taslaklar) == 2
    for t in taslaklar:
        assert t["durum"] == "taslak"
        assert t["ayet_no"] is None and t["ref"] is None
        assert {"arapca", "okunus", "turkce", "ingilizce"} <= t.keys()
    assert len(istemci.get("/taslaklar").json()) == 2
    assert istemci.get("/bolumler/1").json()["ayetler"] == []


def test_onay_sirali_numara_verir(istemci: TestClient) -> None:
    t1, t2 = _bolum_ve_ayet(istemci)
    # Ters sırada onaylansa da numaralar onay sırasına göre verilir
    o2 = istemci.post(f"/taslaklar/{t2['id']}/onayla").json()
    o1 = istemci.post(f"/taslaklar/{t1['id']}/onayla").json()
    assert (o2["ref"], o1["ref"]) == ("Whus 1:1", "Whus 1:2")
    assert istemci.get("/ayetler/1/2").json()["id"] == t1["id"]
    assert istemci.get("/bolumler").json()[0]["ayet_sayisi"] == 2
    assert istemci.get("/taslaklar").json() == []


def test_reddedilen_taslak_silinir(istemci: TestClient) -> None:
    (t1,) = _bolum_ve_ayet(istemci, adet=1)
    assert istemci.delete(f"/taslaklar/{t1['id']}").status_code == 204
    assert istemci.get("/taslaklar").json() == []
    assert istemci.post(f"/taslaklar/{t1['id']}/onayla").status_code == 404


def test_benzer_ayetler_elenir(istemci: TestClient, uretici: SahteUretici) -> None:
    _bolum_ve_ayet(istemci, adet=3)
    uretici.sira = 0  # aynı ayetleri yeniden üretsin
    yanit = istemci.post("/bolumler/1/ayetler", json={"konu": "sabır", "adet": 3}).json()
    assert yanit["uretilen"] == []
    assert yanit["elenen"] == 3


def test_baglam_onayli_ayetleri_icerir(istemci: TestClient, uretici: SahteUretici) -> None:
    (t1,) = _bolum_ve_ayet(istemci, adet=1)
    istemci.post(f"/taslaklar/{t1['id']}/onayla")
    istemci.post("/bolumler/1/ayetler", json={"konu": "ışık", "adet": 1})
    baglam = uretici.son_ayet_cagrisi["bolum_ayetleri"]
    assert [a.ref for a in baglam] == ["Whus 1:1"]


def test_arama_ve_gunun_ayeti(istemci: TestClient) -> None:
    assert istemci.get("/gunun-ayeti").status_code == 404
    for t in _bolum_ve_ayet(istemci, adet=3):
        istemci.post(f"/taslaklar/{t['id']}/onayla")
    sonuc = istemci.get("/ayetler/ara", params={"q": "tohum"}).json()
    assert [a["ingilizce"] for a in sonuc] == ["Every seed carries a forest not yet born."]
    assert istemci.get("/gunun-ayeti").json()["durum"] == "onayli"


def test_olmayan_kayitlar_404(istemci: TestClient) -> None:
    assert istemci.get("/bolumler/9").status_code == 404
    assert istemci.get("/ayetler/1/1").status_code == 404
    assert istemci.post("/bolumler/9/ayetler", json={"konu": "sabır"}).status_code == 404


def test_istek_dogrulama(istemci: TestClient) -> None:
    istemci.post("/bolumler", json={})
    assert istemci.post("/bolumler/1/ayetler", json={"konu": "x"}).status_code == 422
    assert istemci.post("/bolumler/1/ayetler", json={"konu": "sabır", "adet": 8}).status_code == 422


def test_api_anahtari_yazma_islemlerini_korur(tmp_path) -> None:
    ayarlar = ayarlar_olustur(tmp_path, api_anahtari="gizli")
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu), SahteUretici()))
    assert istemci.post("/bolumler", json={}).status_code == 401
    assert istemci.post("/bolumler", json={}, headers={"X-API-Key": "yanlis"}).status_code == 401
    assert istemci.post("/bolumler", json={}, headers={"X-API-Key": "gizli"}).status_code == 201
    assert istemci.get("/bolumler").status_code == 200  # okuma serbest


def test_kanon_diske_kalici_yazilir(tmp_path) -> None:
    ayarlar = ayarlar_olustur(tmp_path)
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu), SahteUretici()))
    (t1,) = _bolum_ve_ayet(istemci, adet=1)
    istemci.post(f"/taslaklar/{t1['id']}/onayla")

    yeni = KanonDeposu(ayarlar.kanon_yolu)
    assert yeni.ayet(1, 1).id == t1["id"]
    assert yeni.bolum(1).ad.turkce == "Zaman"
