from __future__ import annotations

from types import SimpleNamespace

from fastapi.testclient import TestClient

from whus.api import create_app
from whus.config import PROJE_KOKU
from whus.kanon import KanonDeposu
from whus.models import SohbetMesaji
from whus.uretici import ClaudeUretici, DeepSeekUretici, sohbet_mesajlari

from .conftest import SahteUretici, ayarlar_olustur


def _onayli_ayet(istemci: TestClient) -> None:
    istemci.post("/bolumler", json={"tema": "zaman"})
    t = istemci.post("/bolumler/1/ayetler", json={"konu": "sabır", "adet": 1}).json()["uretilen"][0]
    istemci.post(f"/taslaklar/{t['id']}/onayla")


def test_sakiyus_yanit_ve_gercek_referanslar(istemci: TestClient, uretici: SahteUretici) -> None:
    _onayli_ayet(istemci)
    yanit = istemci.post("/sakiyus", json={"mesajlar": [{"rol": "kullanici", "metin": "Sabır nedir?"}]})
    assert yanit.status_code == 200
    veri = yanit.json()
    assert "Whus 1:1" in veri["yanit"]
    # Kanonda olmayan Whus 9:9 kaynak olarak dönmez
    assert [a["ref"] for a in veri["ayetler"]] == ["Whus 1:1"]
    # Kanon küçük olduğu için tamamı ve sure listesi bağlama girer
    baglam = uretici.son_sohbet_cagrisi["baglam"]
    assert "[Whus 1:1]" in baglam
    assert "Zaman" in baglam


def test_sakiyus_odak_ayeti_baglama_eklenir(istemci: TestClient, uretici: SahteUretici) -> None:
    _onayli_ayet(istemci)
    istemci.post(
        "/sakiyus",
        json={"mesajlar": [{"rol": "kullanici", "metin": "Bunu açıkla"}], "odak_bolum": 1, "odak_ayet": 1},
    )
    assert "<odak_ayet>" in uretici.son_sohbet_cagrisi["baglam"]


def test_sakiyus_olmayan_odak_404(istemci: TestClient) -> None:
    yanit = istemci.post(
        "/sakiyus",
        json={"mesajlar": [{"rol": "kullanici", "metin": "?"}], "odak_bolum": 5, "odak_ayet": 5},
    )
    assert yanit.status_code == 404


def test_sakiyus_son_mesaj_okurdan_olmali(istemci: TestClient) -> None:
    yanit = istemci.post(
        "/sakiyus",
        json={"mesajlar": [{"rol": "kullanici", "metin": "a"}, {"rol": "sakiyus", "metin": "b"}]},
    )
    assert yanit.status_code == 422


def test_sakiyus_bos_kanonda_calisir(istemci: TestClient, uretici: SahteUretici) -> None:
    yanit = istemci.post("/sakiyus", json={"mesajlar": [{"rol": "kullanici", "metin": "Merhaba"}]})
    assert yanit.status_code == 200
    assert yanit.json()["ayetler"] == []
    assert "henüz sure yok" in uretici.son_sohbet_cagrisi["baglam"]


def test_sakiyus_dakika_siniri(tmp_path) -> None:
    from dataclasses import replace

    ayarlar = replace(ayarlar_olustur(tmp_path), sohbet_dakika_siniri=2)
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu), SahteUretici()))
    govde = {"mesajlar": [{"rol": "kullanici", "metin": "Merhaba"}]}
    assert istemci.post("/sakiyus", json=govde).status_code == 200
    assert istemci.post("/sakiyus", json=govde).status_code == 200
    assert istemci.post("/sakiyus", json=govde).status_code == 429


def test_sohbet_mesajlari_sirasi() -> None:
    mesajlar = [
        SohbetMesaji(rol="sakiyus", metin="karşılama"),
        SohbetMesaji(rol="kullanici", metin="bir"),
        SohbetMesaji(rol="kullanici", metin="iki"),
        SohbetMesaji(rol="sakiyus", metin="yanıt"),
        SohbetMesaji(rol="kullanici", metin="üç"),
    ]
    assert sohbet_mesajlari(mesajlar) == [
        {"role": "user", "content": "bir\n\niki"},
        {"role": "assistant", "content": "yanıt"},
        {"role": "user", "content": "üç"},
    ]


def test_claude_sohbet_istegi() -> None:
    cagri = {}

    class SahteMesajlar:
        def create(self, **kw):
            cagri.update(kw)
            return SimpleNamespace(
                stop_reason="end_turn",
                content=[SimpleNamespace(type="thinking"), SimpleNamespace(type="text", text="Ben Sakiyus.")],
            )

    istemci = SimpleNamespace(beta=SimpleNamespace(messages=SahteMesajlar()))
    u = ClaudeUretici(
        "claude-opus-5-5",
        "high",
        PROJE_KOKU / "prompts" / "whus_sistem.md",
        client=istemci,
        koken_yolu=PROJE_KOKU / "prompts" / "whus_koken.md",
    )
    yanit = u.sakiyus_yanitla("\n\nBAGLAM", [SohbetMesaji(rol="kullanici", metin="Kimsin?")])
    assert yanit == "Ben Sakiyus."
    assert cagri["messages"] == [{"role": "user", "content": "Kimsin?"}]
    assert "Sen Sakiyus'sun" in cagri["system"]
    assert "<koken>" in cagri["system"]
    assert cagri["system"].endswith("BAGLAM")
    assert "format" not in cagri["output_config"]


def test_deepseek_sohbet_istegi() -> None:
    cagri = {}

    class SahteTamamlama:
        def create(self, **kw):
            cagri.update(kw)
            return SimpleNamespace(
                choices=[SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content="Sor bakalım."))]
            )

    istemci = SimpleNamespace(chat=SimpleNamespace(completions=SahteTamamlama()))
    u = DeepSeekUretici("deepseek-flash", PROJE_KOKU / "prompts" / "whus_sistem.md", client=istemci)
    yanit = u.sakiyus_yanitla("", [SohbetMesaji(rol="kullanici", metin="Selam")])
    assert yanit == "Sor bakalım."
    assert cagri["messages"][0]["role"] == "system"
    assert cagri["messages"][1:] == [{"role": "user", "content": "Selam"}]
    assert "response_format" not in cagri
