"""DeepSeek üreticisi ve sağlayıcı seçimi (ağ yok)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from whus import config
from whus.api import create_app
from whus.config import PROJE_KOKU
from whus.kanon import KanonDeposu
from whus.models import Bolum, BolumAdi
from whus.uretici import ClaudeUretici, DeepSeekUretici, UretimHatasi, uretici_olustur

from .conftest import ORNEK_AYETLER, ayarlar_olustur

BOLUM = Bolum(no=1, ad=BolumAdi(arapca="الزَّمَن", turkce="Zaman", ingilizce="Time"), tema="Zaman")
SISTEM = PROJE_KOKU / "prompts" / "whus_sistem.md"


class SahteTamamlama:
    """client.chat.completions.create çağrılarına sırayla hazır yanıtlar verir."""

    def __init__(self, yanitlar: list[tuple[str | None, str]]) -> None:
        self.yanitlar = list(yanitlar)
        self.cagrilar: list[dict] = []

    def create(self, **kwargs):
        self.cagrilar.append(kwargs)
        icerik, bitis = self.yanitlar.pop(0)
        secim = SimpleNamespace(finish_reason=bitis, message=SimpleNamespace(content=icerik))
        return SimpleNamespace(choices=[secim])


def _uretici(*yanitlar: tuple[str | None, str]) -> tuple[DeepSeekUretici, SahteTamamlama]:
    tamamlama = SahteTamamlama(list(yanitlar))
    client = SimpleNamespace(chat=SimpleNamespace(completions=tamamlama))
    return DeepSeekUretici("deepseek-flash", SISTEM, client=client), tamamlama


def _ayet_json(adet: int = 2) -> str:
    return json.dumps({"ayetler": [a.model_dump() for a in ORNEK_AYETLER[:adet]]}, ensure_ascii=False)


def test_istek_json_modunda_kurulur_ve_cozulur() -> None:
    uretici, tamamlama = _uretici((_ayet_json(), "stop"))
    ayetler = uretici.ayet_olustur(BOLUM, "sabır", 2, [], [])

    assert [a.ingilizce for a in ayetler] == [ORNEK_AYETLER[0].ingilizce, ORNEK_AYETLER[1].ingilizce]
    p = tamamlama.cagrilar[0]
    assert p["model"] == "deepseek-flash"
    assert p["response_format"] == {"type": "json_object"}
    sistem, kullanici = p["messages"]
    assert sistem["role"] == "system" and "Whus" in sistem["content"]
    # DeepSeek JSON modu istemde "json" kelimesi ve bir biçim örneği ister
    assert "JSON" in sistem["content"] and '"ayetler"' in sistem["content"]
    assert "<konu>sabır</konu>" in kullanici["content"]


def test_bolum_olusturma() -> None:
    veri = {"ad": {"arapca": "النُّور", "turkce": "Işık", "ingilizce": "Light"}, "tema": "Işığın yolu"}
    uretici, tamamlama = _uretici((json.dumps(veri, ensure_ascii=False), "stop"))
    bolum = uretici.bolum_olustur(None, [])
    assert bolum.ad.turkce == "Işık"
    assert '"tema"' in tamamlama.cagrilar[0]["messages"][0]["content"]


def test_bos_yanit_bir_kez_yeniden_denenir() -> None:
    uretici, tamamlama = _uretici(("   ", "stop"), (_ayet_json(1), "stop"))
    assert len(uretici.ayet_olustur(BOLUM, "sabır", 1, [], [])) == 1
    assert len(tamamlama.cagrilar) == 2


def test_hep_bos_yanit_hata_verir() -> None:
    uretici, _ = _uretici(("", "stop"), (None, "stop"))
    with pytest.raises(UretimHatasi, match="boş"):
        uretici.ayet_olustur(BOLUM, "sabır", 1, [], [])


def test_kesilen_yanit_hata_verir() -> None:
    uretici, _ = _uretici(('{"ayetler": [', "length"))
    with pytest.raises(UretimHatasi, match="kesildi"):
        uretici.ayet_olustur(BOLUM, "sabır", 1, [], [])


def test_sema_disi_json_hata_verir() -> None:
    uretici, _ = _uretici((json.dumps({"ayetler": [{"arapca": "x"}]}), "stop"))
    with pytest.raises(UretimHatasi, match="biçimde"):
        uretici.ayet_olustur(BOLUM, "sabır", 1, [], [])


def test_dizi_donerse_hata_verir() -> None:
    uretici, _ = _uretici(("[1, 2]", "stop"))
    with pytest.raises(UretimHatasi, match="nesnesi"):
        uretici.ayet_olustur(BOLUM, "sabır", 1, [], [])


# --- Sağlayıcı seçimi --------------------------------------------------------


def test_ayarlar_saglayiciya_gore_varsayilan_model_secer(monkeypatch) -> None:
    monkeypatch.setattr(config, "load_dotenv", lambda *_: None)
    monkeypatch.delenv("WHUS_MODEL", raising=False)

    monkeypatch.setenv("WHUS_SAGLAYICI", "deepseek")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-test")
    ayarlar = config.ayarlari_yukle()
    assert (ayarlar.saglayici, ayarlar.model, ayarlar.deepseek_api_anahtari) == ("deepseek", "deepseek-flash", "sk-test")

    monkeypatch.setenv("WHUS_SAGLAYICI", "claude")
    assert config.ayarlari_yukle().model == "claude-opus-5-5"

    monkeypatch.setenv("WHUS_SAGLAYICI", "deepseek")
    monkeypatch.setenv("WHUS_MODEL", "deepseek-v4-pro")
    assert config.ayarlari_yukle().model == "deepseek-v4-pro"


def test_gecersiz_saglayici_reddedilir(monkeypatch) -> None:
    monkeypatch.setattr(config, "load_dotenv", lambda *_: None)
    monkeypatch.setenv("WHUS_SAGLAYICI", "gpt")
    with pytest.raises(ValueError, match="WHUS_SAGLAYICI"):
        config.ayarlari_yukle()


def test_uretici_olustur_saglayiciyi_izler(tmp_path) -> None:
    from dataclasses import replace

    ayarlar = ayarlar_olustur(tmp_path)
    assert isinstance(uretici_olustur(ayarlar), ClaudeUretici)
    ds = uretici_olustur(replace(ayarlar, saglayici="deepseek", model="deepseek-flash", deepseek_api_anahtari="sk-x"))
    assert isinstance(ds, DeepSeekUretici) and ds.model == "deepseek-flash"


def test_anahtarsiz_deepseek_503_doner(tmp_path) -> None:
    from dataclasses import replace

    ayarlar = replace(ayarlar_olustur(tmp_path), saglayici="deepseek", model="deepseek-flash")
    istemci = TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu)))
    assert istemci.get("/saglik").json()["saglayici"] == "deepseek"
    yanit = istemci.post("/bolumler", json={})
    assert yanit.status_code == 503
    assert "DEEPSEEK_API_KEY" in yanit.json()["detail"]
