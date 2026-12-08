from __future__ import annotations

from fastapi.testclient import TestClient

from whus import istemler
from whus.api import create_app
from whus.kanon import KanonDeposu
from whus.models import Bolum, BolumAdi

from .conftest import SahteUretici, ayarlar_olustur


def test_elle_ayet_taslak_olarak_kaydedilir(istemci: TestClient) -> None:
    assert istemci.post("/bolumler", json={"tema": "kibir"}).status_code == 201
    yanit = istemci.post(
        "/bolumler/1/ayetler/elle",
        json={"konu": "kibir", "turkce": "Kibirli olan kendi kurduğu duvara çarpar."},
    )
    assert yanit.status_code == 201
    veri = yanit.json()
    assert veri["durum"] == "taslak"
    assert veri["turkce"] == "Kibirli olan kendi kurduğu duvara çarpar."
    assert veri["arapca"] == ""
    assert len(istemci.get("/taslaklar").json()) == 1


def test_elle_ayet_ai_ile_gelistirilerek_kaydedilir(istemci: TestClient, uretici: SahteUretici) -> None:
    istemci.post("/bolumler", json={"tema": "kibir"})
    yanit = istemci.post(
        "/bolumler/1/ayetler/elle",
        json={
            "konu": "kibir",
            "turkce": "Kibirli olan sonunda kırılır",
            "ai_duzenle": True,
        },
    )
    assert yanit.status_code == 201
    veri = yanit.json()
    assert "Whus'un hükmü" in veri["turkce"]
    assert veri["arapca"] != ""
    assert veri["ingilizce"] != ""
    assert uretici.son_duzenle_cagrisi["konu"] == "kibir"


def test_taslak_elle_guncellenir(istemci: TestClient) -> None:
    istemci.post("/bolumler", json={"tema": "su"})
    t = istemci.post(
        "/bolumler/1/ayetler/elle",
        json={"konu": "su", "turkce": "İlk taslak metni."},
    ).json()

    guncel = istemci.patch(
        f"/taslaklar/{t['id']}",
        json={
            "konu": "tatlı su",
            "turkce": "Tatlı su yalnız eğilenlerin avucunda durur.",
            "ingilizce": "Sweet water stays only in the palms of those who bow.",
        },
    )
    assert guncel.status_code == 200
    veri = guncel.json()
    assert veri["konu"] == "tatlı su"
    assert veri["turkce"] == "Tatlı su yalnız eğilenlerin avucunda durur."
    assert veri["ingilizce"] == "Sweet water stays only in the palms of those who bow."


def test_taslak_ai_ile_ima_ve_dil_gelistirme(istemci: TestClient, uretici: SahteUretici) -> None:
    istemci.post("/bolumler", json={"tema": "su"})
    t = istemci.post(
        "/bolumler/1/ayetler/elle",
        json={"konu": "su", "turkce": "Suyu satan kurur"},
    ).json()

    yanit = istemci.post(
        f"/taslaklar/{t['id']}/duzenle",
        json={"yonerge": "imayı keskinleştir"},
    )
    assert yanit.status_code == 200
    veri = yanit.json()
    assert "Whus'un hükmü" in veri["turkce"]
    assert veri["arapca"] != ""
    assert uretici.son_duzenle_cagrisi["yonerge"] == "imayı keskinleştir"


def test_onayli_ayet_veya_olmayan_taslak_duzenlenemez(istemci: TestClient) -> None:
    istemci.post("/bolumler", json={"tema": "su"})
    t = istemci.post(
        "/bolumler/1/ayetler/elle",
        json={"konu": "su", "turkce": "Taslak metin."},
    ).json()
    istemci.post(f"/taslaklar/{t['id']}/onayla")

    assert istemci.patch(f"/taslaklar/{t['id']}", json={"turkce": "Yeni metin"}).status_code == 404
    assert istemci.post(f"/taslaklar/{t['id']}/duzenle", json={}).status_code == 404
    assert istemci.post("/bolumler/9/ayetler/elle", json={"konu": "su", "turkce": "Deneme"}).status_code == 404


def test_elle_ve_duzenle_api_anahtari_ile_korunur(tmp_path) -> None:
    ayarlar = ayarlar_olustur(tmp_path, api_anahtari="gizli")
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu), SahteUretici()))
    baslik = {"X-API-Key": "gizli"}
    istemci.post("/bolumler", json={}, headers=baslik)

    assert istemci.post("/bolumler/1/ayetler/elle", json={"konu": "su", "turkce": "Deneme"}).status_code == 401
    t = istemci.post("/bolumler/1/ayetler/elle", json={"konu": "su", "turkce": "Deneme"}, headers=baslik).json()
    assert istemci.patch(f"/taslaklar/{t['id']}", json={"turkce": "Yeni"}).status_code == 401
    assert istemci.post(f"/taslaklar/{t['id']}/duzenle", json={}).status_code == 401
    assert istemci.patch(f"/taslaklar/{t['id']}", json={"turkce": "Yeni"}, headers=baslik).status_code == 200
    assert istemci.post(f"/taslaklar/{t['id']}/duzenle", json={}, headers=baslik).status_code == 200


def test_ayet_duzenle_istemi_ima_ve_yonergeyi_icerir() -> None:
    bolum = Bolum(no=1, ad=BolumAdi(arapca="الْمَاءُ", turkce="Su", ingilizce="Water"), tema="Su ve kibir")
    istek = istemler.ayet_duzenle_istemi(
        bolum=bolum,
        konu="kibir",
        arapca="",
        okunus="",
        turkce="Kibirli olan yıkılır.",
        ingilizce="",
        yonerge="Sakiyus'a ima ekle",
        bolum_ayetleri=[],
        ilgili=[],
    )
    assert "<mevcut_taslak>" in istek
    assert "Kibirli olan yıkılır." in istek
    assert "<duzenleme_yonergesi>Sakiyus'a ima ekle</duzenleme_yonergesi>" in istek
    assert "imayı" in istek
