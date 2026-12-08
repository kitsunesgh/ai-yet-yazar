"""Whus veri modelleri."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, computed_field


def simdi() -> datetime:
    return datetime.now(timezone.utc)


# --- Üretici çıktıları -------------------------------------------------------


class AyetMetni(BaseModel):
    """Bir ayetin dört biçimi."""

    arapca: str = Field(description="Harekeli Arapça asıl metin")
    okunus: str = Field(description="Latin harfleriyle okunuş")
    turkce: str = Field(description="Türkçe anlam")
    ingilizce: str = Field(description="İngilizce çeviri")


class BolumAdi(BaseModel):
    arapca: str
    turkce: str
    ingilizce: str


class BolumTaslak(BaseModel):
    ad: BolumAdi
    tema: str


# --- Kanon kayıtları ---------------------------------------------------------


class Bolum(BaseModel):
    no: int
    ad: BolumAdi
    tema: str
    olusturulma: datetime = Field(default_factory=simdi)


class Ayet(AyetMetni):
    id: str
    bolum_no: int
    ayet_no: int | None = None
    durum: Literal["taslak", "onayli"] = "taslak"
    konu: str
    olusturulma: datetime = Field(default_factory=simdi)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def ref(self) -> str | None:
        if self.ayet_no is None:
            return None
        return f"Whus {self.bolum_no}:{self.ayet_no}"


class Kanon(BaseModel):
    bolumler: list[Bolum] = Field(default_factory=list)
    ayetler: list[Ayet] = Field(default_factory=list)


# --- API istek / yanıtları ---------------------------------------------------


class BolumIstek(BaseModel):
    tema: str | None = Field(default=None, max_length=500, description="Bölümün işleyeceği tema (boşsa Whus seçer)")


class BolumGuncelleIstek(BaseModel):
    turkce: str | None = Field(default=None, min_length=1, max_length=200, description="Yeni Türkçe sure adı")
    arapca: str | None = Field(default=None, min_length=1, max_length=200, description="Yeni Arapça sure adı")
    ingilizce: str | None = Field(default=None, min_length=1, max_length=200, description="Yeni İngilizce sure adı")
    tema: str | None = Field(default=None, min_length=1, max_length=500, description="Yeni sure teması")


class AyetIstek(BaseModel):
    konu: str = Field(min_length=2, max_length=300, description="Ayetlerin işleyeceği konu")
    adet: int = Field(default=1, ge=1, le=7, description="Üretilecek ayet sayısı")


class ElleAyetIstek(BaseModel):
    konu: str = Field(min_length=2, max_length=300, description="Ayetin işlediği konu")
    turkce: str = Field(min_length=2, max_length=2000, description="Elle yazılan Türkçe ayet metni")
    arapca: str = Field(default="", max_length=2000, description="İsteğe bağlı harekeli Arapça metin")
    okunus: str = Field(default="", max_length=2000, description="İsteğe bağlı Latin harfleriyle okunuş")
    ingilizce: str = Field(default="", max_length=2000, description="İsteğe bağlı İngilizce çeviri")
    ai_duzenle: bool = Field(
        default=False,
        description="Açık olursa yapay zekâ metnin imasını ve dilini geliştirir, dört biçimi tamamlar",
    )


class TaslakGuncelleIstek(BaseModel):
    konu: str | None = Field(default=None, min_length=2, max_length=300)
    arapca: str | None = Field(default=None, max_length=2000)
    okunus: str | None = Field(default=None, max_length=2000)
    turkce: str | None = Field(default=None, min_length=2, max_length=2000)
    ingilizce: str | None = Field(default=None, max_length=2000)


class TaslakDuzenleIstek(BaseModel):
    yonerge: str | None = Field(
        default=None,
        max_length=500,
        description="İma ve dil geliştirme için isteğe bağlı yönlendirme",
    )


class BolumOzet(Bolum):
    ayet_sayisi: int


class BolumDetay(Bolum):
    ayetler: list[Ayet]


class UretimYaniti(BaseModel):
    uretilen: list[Ayet]
    elenen: int = Field(description="Kanondaki ayetlere çok benzediği için elenen ayet sayısı")
