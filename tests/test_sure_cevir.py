from __future__ import annotations

from fastapi.testclient import TestClient

from whus import istemler
from whus.api import create_app
from whus.kanon import KanonDeposu

from .conftest import SahteUretici, ayarlar_olustur


def test_koken_bolumleri_listelenir(istemci: TestClient) -> None:
    yanit = istemci.get("/koken")
    assert yanit.status_code == 200
    bolumler = yanit.json()
    assert len(bolumler) >= 5
    basliklar = [b["baslik"] for b in bolumler]
    assert any("Başlangıç" in b for b in basliklar)
    assert any("Bakır Terazi" in b for b in basliklar)
    assert not any(b.startswith("Kişiler") for b in basliklar)


def test_metinden_yeni_sure_ve_ayet_cevirme(istemci: TestClient, uretici: SahteUretici) -> None:
    yanit = istemci.post(
        "/sureye-cevir",
        json={
            "metin": "Sakiyus pazar meydanında babasının hileli bakır terazisini tek taşla kırdı.",
            "agiz": "peygamber",
            "adet": 2,
        },
    )
    assert yanit.status_code == 201
    veri = yanit.json()
    assert veri["bolum"]["no"] == 1
    assert veri["bolum"]["ad"]["turkce"] == "Terazi"
    assert len(veri["uretilen"]) == 2
    assert veri["uretilen"][0]["durum"] == "taslak"
    assert uretici.son_cevir_cagrisi["agiz"] == "peygamber"
    assert uretici.son_cevir_cagrisi["hedef_bolum"] is None


def test_metinden_mevcut_sureye_yaratici_agziyla_cevirme(istemci: TestClient, uretici: SahteUretici) -> None:
    istemci.post("/bolumler", json={"tema": "su"})
    yanit = istemci.post(
        "/sureye-cevir",
        json={
            "metin": "Whus ilk damlayı Tatlı Su ve Tuzlu Su diye ikiye böldü ve Taru kibre yenildi.",
            "agiz": "yaratici",
            "adet": 1,
            "bolum_no": 1,
            "konu": "İlk Sönüş",
        },
    )
    assert yanit.status_code == 201
    veri = yanit.json()
    assert veri["bolum"]["no"] == 1
    assert len(veri["uretilen"]) == 1
    assert veri["uretilen"][0]["konu"] == "İlk Sönüş"
    assert uretici.son_cevir_cagrisi["agiz"] == "yaratici"
    assert uretici.son_cevir_cagrisi["hedef_bolum"].no == 1


def test_olmayan_sureye_cevirme_404(istemci: TestClient) -> None:
    yanit = istemci.post(
        "/sureye-cevir",
        json={
            "metin": "Bu metin var olmayan bir sureye çevrilmek isteniyor.",
            "agiz": "ilahi",
            "adet": 1,
            "bolum_no": 9,
        },
    )
    assert yanit.status_code == 404


def test_sureye_cevir_api_anahtari_ister(tmp_path) -> None:
    ayarlar = ayarlar_olustur(tmp_path, api_anahtari="gizli")
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu), SahteUretici()))
    govde = {"metin": "Sakiyus Tarsius'a kan dökülmeden girdi ve tunç mührü aldı.", "agiz": "ilahi", "adet": 1}
    assert istemci.post("/sureye-cevir", json=govde).status_code == 401
    assert istemci.post("/sureye-cevir", json=govde, headers={"X-API-Key": "gizli"}).status_code == 201


def test_metin_cevir_istemi_agiz_talimatini_ekler() -> None:
    for agiz, beklenen in [
        ("ilahi", "İlahi Anlatıcı"),
        ("yaratici", "Azamet Çoğulu"),
        ("peygamber", "Peygamber Ağzı (Sakiyus)"),
    ]:
        istek = istemler.metin_cevir_istemi(
            metin="Örnek kaynak metin burada yer alıyor.",
            agiz=agiz,
            adet=3,
            mevcut_bolumler=[],
            hedef_bolum=None,
            bolum_ayetleri=[],
        )
        assert beklenen in istek
        assert "<kaynak_metin>" in istek
        assert "tam olarak **3 ayet**" in istek


def test_cevir_sistem_istemi_baglami_sisirmez_ve_celiskili_yasak_icermez() -> None:
    from whus.config import PROJE_KOKU

    sistem = istemler.cevir_sistem_istemi(
        PROJE_KOKU / "prompts" / "whus_sistem.md",
        PROJE_KOKU / "prompts" / "whus_koken.md",
    )
    assert "YALNIZCA `<kaynak_metin>`" in sistem
    assert "<koken_sozlugu>" in sistem
    assert "Sakiyus" in sistem
    # Tam anlatı ve çelişkili 'tekrar etmemeli' kuralı çeviri moduna girmemeli
    assert "<koken>" not in sistem
    assert "bu metni tekrar etmemeli" not in sistem
    assert "EN BAŞTA SADECE WHUS VARDI" not in sistem


def test_sureye_cevir_onceki_ayet_baglamini_sinirlar(istemci: TestClient, uretici: SahteUretici) -> None:
    istemci.post("/bolumler", json={"tema": "su"})
    for i in range(8):
        t = istemci.post(
            "/bolumler/1/ayetler/elle",
            json={"konu": f"konu {i}", "turkce": f"Ayet metni numara {i} farklı içerik {i*17}."},
        ).json()
        istemci.post(f"/taslaklar/{t['id']}/onayla")

    yanit = istemci.post(
        "/sureye-cevir",
        json={
            "metin": "Kaptan Haren siyah obsidyen aynasını Sakiyus'a sundu ve gemisi yedi gün durgunlukta kaldı.",
            "agiz": "ilahi",
            "adet": 1,
            "bolum_no": 1,
            "konu": "Siyah Ayna",
        },
    )
    assert yanit.status_code == 201
    assert len(uretici.son_cevir_cagrisi["bolum_ayetleri"]) == 5
    assert uretici.son_cevir_cagrisi["konu"] == "Siyah Ayna"
