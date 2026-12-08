from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from whus.api import create_app
from whus.config import PROJE_KOKU, Ayarlar
from whus.kanon import KanonDeposu
from whus.models import Ayet, AyetMetni, Bolum, BolumAdi, BolumTaslak

ORNEK_AYETLER = [
    AyetMetni(
        arapca="النُّورُ لَا يَسْأَلُ الظِّلَّ عَنْ طَرِيقِهِ",
        okunus="en-nûru lâ yes'elu'z-zılle an tarîkih",
        turkce="Işık gölgeye yolunu sormaz.",
        ingilizce="Light does not ask the shadow for its way.",
    ),
    AyetMetni(
        arapca="وَالْمَاءُ يَحْفِرُ الصَّخْرَ بِالصَّبْرِ لَا بِالْقُوَّةِ",
        okunus="ve'l-mâu yahfiru's-sahra bi's-sabri lâ bi'l-kuvveh",
        turkce="Su taşı güçle değil, sabırla oyar.",
        ingilizce="Water carves the stone with patience, not with force.",
    ),
    AyetMetni(
        arapca="كُلُّ بَذْرَةٍ تَحْمِلُ غَابَةً لَمْ تُولَدْ بَعْدُ",
        okunus="kullu bezretin tahmilu gâbeten lem tûled ba'd",
        turkce="Her tohum henüz doğmamış bir orman taşır.",
        ingilizce="Every seed carries a forest not yet born.",
    ),
]


class SahteUretici:
    """Gerçek API çağrısı yapmadan sırayla örnek ayetler döndürür."""

    def __init__(self) -> None:
        self.sira = 0
        self.son_ayet_cagrisi: dict | None = None

    def bolum_olustur(self, tema: str | None, mevcut: list[Bolum]) -> BolumTaslak:
        return BolumTaslak(
            ad=BolumAdi(arapca="الزَّمَن", turkce="Zaman", ingilizce="Time"),
            tema=tema or "Zamanın akışı ve izleri",
        )

    def ayet_olustur(
        self, bolum: Bolum, konu: str, adet: int, bolum_ayetleri: list[Ayet], ilgili: list[Ayet]
    ) -> list[AyetMetni]:
        self.son_ayet_cagrisi = {"bolum_ayetleri": bolum_ayetleri, "ilgili": ilgili}
        sonuc = [ORNEK_AYETLER[(self.sira + i) % len(ORNEK_AYETLER)] for i in range(adet)]
        self.sira += adet
        return sonuc

    def ayet_duzenle(
        self,
        bolum: Bolum,
        konu: str,
        taslak: AyetMetni,
        yonerge: str | None,
        bolum_ayetleri: list[Ayet],
        ilgili: list[Ayet],
    ) -> AyetMetni:
        self.son_duzenle_cagrisi = {
            "konu": konu,
            "taslak": taslak,
            "yonerge": yonerge,
            "bolum_ayetleri": bolum_ayetleri,
            "ilgili": ilgili,
        }
        return AyetMetni(
            arapca="إِنَّ الْكِبْرَ يَنْكَسِرُ عِنْدَ أَوَّلِ قَطْرَةٍ",
            okunus="inne'l-kibra yenkesiru inde evveli katrah",
            turkce=f"{taslak.turkce.rstrip('.')} — ve Whus'un hükmü kibri ilk damlada kırar.",
            ingilizce="Arrogance breaks at the first drop by the decree of Whus.",
        )

    def sureye_cevir(
        self,
        metin: str,
        agiz: str,
        adet: int,
        mevcut_bolumler: list[Bolum],
        hedef_bolum: Bolum | None,
        bolum_ayetleri: list[Ayet],
        konu: str | None = None,
    ) -> tuple[BolumTaslak | None, list[AyetMetni]]:
        self.son_cevir_cagrisi = {
            "metin": metin,
            "agiz": agiz,
            "adet": adet,
            "hedef_bolum": hedef_bolum,
            "bolum_ayetleri": bolum_ayetleri,
            "konu": konu,
        }
        bolum_taslak = (
            None
            if hedef_bolum is not None
            else BolumTaslak(
                ad=BolumAdi(arapca="الْمِيزَانُ", turkce="Terazi", ingilizce="The Scale"),
                tema=f"Kaynak metinden ({agiz}) sure",
            )
        )
        sonuc = [ORNEK_AYETLER[(self.sira + i) % len(ORNEK_AYETLER)] for i in range(adet)]
        self.sira += adet
        return bolum_taslak, sonuc

    def sakiyus_yanitla(self, baglam: str, mesajlar: list) -> str:
        self.son_sohbet_cagrisi = {"baglam": baglam, "mesajlar": mesajlar}
        return self.sohbet_yaniti

    sohbet_yaniti = "Su taşı sabırla oyar, Whus 1:1 bunu söyler. Whus 9:9 diye bir ayet yok."


def ayarlar_olustur(tmp_path: Path, api_anahtari: str | None = None) -> Ayarlar:
    return Ayarlar(
        model="claude-opus-5-5",
        effort="high",
        kanon_yolu=tmp_path / "kanon.json",
        sistem_istemi_yolu=PROJE_KOKU / "prompts" / "whus_sistem.md",
        api_anahtari=api_anahtari,
        host="127.0.0.1",
        port=8000,
        koken_yolu=PROJE_KOKU / "prompts" / "whus_koken.md",
    )


@pytest.fixture
def uretici() -> SahteUretici:
    return SahteUretici()


@pytest.fixture
def istemci(tmp_path: Path, uretici: SahteUretici) -> TestClient:
    ayarlar = ayarlar_olustur(tmp_path)
    return TestClient(create_app(ayarlar, KanonDeposu(ayarlar.kanon_yolu), uretici))
