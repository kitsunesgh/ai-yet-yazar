from __future__ import annotations

from fastapi.testclient import TestClient

from whus.api import create_app
from whus.kanon import KanonDeposu

from .conftest import SahteUretici, ayarlar_olustur


def test_sure_adi_ve_temasi_guncellenir(istemci: TestClient) -> None:
    assert istemci.post("/bolumler", json={"tema": "zaman"}).status_code == 201
    yanit = istemci.patch(
        "/bolumler/1",
        json={
            "turkce": "İki Su",
            "arapca": "الْمَاءَانِ",
            "ingilizce": "The Two Waters",
            "tema": "Tatlı su ve tuzlu su arasındaki imtihan",
        },
    )
    assert yanit.status_code == 200
    veri = yanit.json()
    assert veri["ad"] == {"arapca": "الْمَاءَانِ", "turkce": "İki Su", "ingilizce": "The Two Waters"}
    assert veri["tema"] == "Tatlı su ve tuzlu su arasındaki imtihan"
    assert istemci.get("/bolumler/1").json()["ad"]["turkce"] == "İki Su"


def test_bos_sure_dogrudan_silinir(istemci: TestClient) -> None:
    istemci.post("/bolumler", json={"tema": "zaman"})
    assert istemci.delete("/bolumler/1").status_code == 204
    assert istemci.get("/bolumler").json() == []
    assert istemci.get("/bolumler/1").status_code == 404


def test_ayetli_sure_onaysiz_409_zorla_ile_silinir(istemci: TestClient) -> None:
    istemci.post("/bolumler", json={"tema": "zaman"})
    t1 = istemci.post("/bolumler/1/ayetler/elle", json={"konu": "su", "turkce": "Birinci ayet."}).json()
    istemci.post(f"/taslaklar/{t1['id']}/onayla")
    istemci.post("/bolumler/1/ayetler/elle", json={"konu": "kibir", "turkce": "Taslak ayet."})

    red = istemci.delete("/bolumler/1")
    assert red.status_code == 409
    detay = red.json()
    assert detay["onayli"] == 1
    assert detay["taslak"] == 1

    onay = istemci.delete("/bolumler/1", params={"zorla": True})
    assert onay.status_code == 204
    assert istemci.get("/bolumler").json() == []
    assert istemci.get("/taslaklar").json() == []


def test_olmayan_sure_guncelleme_ve_silme_404(istemci: TestClient) -> None:
    assert istemci.patch("/bolumler/9", json={"turkce": "Yeni"}).status_code == 404
    assert istemci.delete("/bolumler/9").status_code == 404


def test_sure_guncelleme_ve_silme_api_anahtari_ister(tmp_path) -> None:
    ayarlar = ayarlar_olustur(tmp_path, api_anahtari="gizli")
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu), SahteUretici()))
    baslik = {"X-API-Key": "gizli"}
    istemci.post("/bolumler", json={}, headers=baslik)

    assert istemci.patch("/bolumler/1", json={"turkce": "Yeni"}).status_code == 401
    assert istemci.delete("/bolumler/1").status_code == 401
    assert istemci.patch("/bolumler/1", json={"turkce": "Yeni"}, headers=baslik).status_code == 200
    assert istemci.delete("/bolumler/1", headers=baslik).status_code == 204
