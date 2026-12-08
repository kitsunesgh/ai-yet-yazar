"""Üretici ile kanonu birleştiren iş mantığı."""

from __future__ import annotations

import re

from . import istemler
from .kanon import BulunamadiHatasi, KanonDeposu, benzerlik
from .models import Ayet, AyetMetni, Bolum, SohbetMesaji
from .uretici import Uretici

BENZERLIK_ESIGI = 0.6
BOLUM_BAGLAM_SINIRI = 30
CEVIR_BAGLAM_SINIRI = 5
ILGILI_BAGLAM_SINIRI = 8
# Kanon bu sayıdan küçükse Sakiyus'a tamamı verilir; büyükse soruyla ilgili olanlar aranır.
# Ayet başına bağlam satırı kısa olduğundan birkaç yüz ayete kadar tamamını vermek ucuzdur.
SOHBET_TUM_KANON_SINIRI = 350
SOHBET_ILGILI_SINIRI = 12
SOHBET_REF_SINIRI = 6
_REF = re.compile(r"Whus\s+(\d{1,4})\s*:\s*(\d{1,4})")


class WhusServisi:
    def __init__(self, depo: KanonDeposu, uretici: Uretici) -> None:
        self.depo = depo
        self.uretici = uretici

    def bolum_olustur(self, tema: str | None) -> Bolum:
        taslak = self.uretici.bolum_olustur(tema, self.depo.bolumler())
        return self.depo.bolum_ekle(taslak)

    def ayet_uret(self, bolum_no: int, konu: str, adet: int) -> tuple[list[Ayet], int]:
        """Taslak ayet üretir; kanondakilere ya da birbirine çok benzeyenleri eler.

        Dönen değer: (kaydedilen taslaklar, elenen sayısı)
        """
        bolum = self.depo.bolum(bolum_no)
        bolum_ayetleri = self.depo.onayli_ayetler(bolum_no)[-BOLUM_BAGLAM_SINIRI:]
        ilgili = self.depo.ara(konu, limit=ILGILI_BAGLAM_SINIRI, haric_bolum=bolum_no)

        metinler = self.uretici.ayet_olustur(bolum, konu, adet, bolum_ayetleri, ilgili)

        karsilastirilacak: list[AyetMetni] = list(self.depo.tum_ayetler())
        kabul: list[AyetMetni] = []
        for metin in metinler:
            if any(benzerlik(metin, eski) >= BENZERLIK_ESIGI for eski in karsilastirilacak):
                continue
            kabul.append(metin)
            karsilastirilacak.append(metin)

        kaydedilen = self.depo.taslak_ekle(bolum_no, konu, kabul) if kabul else []
        return kaydedilen, len(metinler) - len(kabul)

    def elle_ayet_ekle(
        self,
        bolum_no: int,
        konu: str,
        metin: AyetMetni,
        ai_duzenle: bool = False,
    ) -> Ayet:
        """Elle yazılan ayeti taslak olarak ekler; istenirse ima ve dilini AI ile geliştirir."""
        bolum = self.depo.bolum(bolum_no)
        if ai_duzenle:
            bolum_ayetleri = self.depo.onayli_ayetler(bolum_no)[-BOLUM_BAGLAM_SINIRI:]
            ilgili = self.depo.ara(konu, limit=ILGILI_BAGLAM_SINIRI, haric_bolum=bolum_no)
            metin = self.uretici.ayet_duzenle(bolum, konu, metin, None, bolum_ayetleri, ilgili)
        return self.depo.taslak_ekle(bolum_no, konu, [metin])[0]

    def taslak_ai_duzenle(self, ayet_id: str, yonerge: str | None = None) -> Ayet:
        """Mevcut taslağın imasını, üslubunu ve dilini yapay zekâ ile geliştirir."""
        taslak = self.depo.taslak(ayet_id)
        bolum = self.depo.bolum(taslak.bolum_no)
        bolum_ayetleri = self.depo.onayli_ayetler(taslak.bolum_no)[-BOLUM_BAGLAM_SINIRI:]
        ilgili = self.depo.ara(taslak.konu, limit=ILGILI_BAGLAM_SINIRI, haric_bolum=taslak.bolum_no)
        yeni = self.uretici.ayet_duzenle(bolum, taslak.konu, taslak, yonerge, bolum_ayetleri, ilgili)
        return self.depo.taslak_guncelle(ayet_id, **yeni.model_dump())

    def metni_sureye_cevir(
        self,
        metin: str,
        agiz: str,
        adet: int,
        bolum_no: int | None = None,
        konu: str | None = None,
    ) -> tuple[Bolum, list[Ayet], int]:
        """Köken bölümünü veya serbest metni seçilen anlatım ağzıyla sureye/ayetlere çevirir."""
        hedef_bolum = self.depo.bolum(bolum_no) if bolum_no is not None else None
        bolum_ayetleri = self.depo.onayli_ayetler(bolum_no)[-CEVIR_BAGLAM_SINIRI:] if bolum_no is not None else []
        mevcut_bolumler = self.depo.bolumler()

        bolum_taslak, metinler = self.uretici.sureye_cevir(
            metin, agiz, adet, mevcut_bolumler, hedef_bolum, bolum_ayetleri, konu=konu
        )
        bolum = hedef_bolum if hedef_bolum is not None else self.depo.bolum_ekle(bolum_taslak)  # type: ignore[arg-type]

        karsilastirilacak: list[AyetMetni] = list(self.depo.tum_ayetler())
        kabul: list[AyetMetni] = []
        for m in metinler:
            if any(benzerlik(m, eski) >= BENZERLIK_ESIGI for eski in karsilastirilacak):
                continue
            kabul.append(m)
            karsilastirilacak.append(m)

        konu_etiketi = (konu or "").strip() or f"{bolum.ad.turkce} ({agiz})"
        kaydedilen = self.depo.taslak_ekle(bolum.no, konu_etiketi, kabul) if kabul else []
        return bolum, kaydedilen, len(metinler) - len(kabul)

    def sakiyus_sohbet(
        self,
        mesajlar: list[SohbetMesaji],
        odak_bolum: int | None = None,
        odak_ayet: int | None = None,
    ) -> tuple[str, list[Ayet]]:
        """Sakiyus'a kanon bağlamıyla soru sorar; yanıtta referansı geçen onaylı ayetleri de döndürür."""
        odak = self.depo.ayet(odak_bolum, odak_ayet) if odak_bolum and odak_ayet else None

        tum = self.depo.onayli_ayetler()
        if len(tum) <= SOHBET_TUM_KANON_SINIRI:
            ilgili = tum
        else:
            okur = [m.metin for m in mesajlar if m.rol == "kullanici"][-2:]
            # Kısa bağlaçlar ("ve", "bu") önek eşleşmesiyle her ayete uyduğu için atılır.
            sorgu = " ".join(k for k in " ".join(okur).split() if len(k) >= 3)
            ilgili = self.depo.ara(sorgu, limit=SOHBET_ILGILI_SINIRI) if sorgu else []
            if odak is not None and odak not in ilgili:
                ilgili.insert(0, odak)

        baglam = istemler.sakiyus_baglami(self.depo.bolumler(), ilgili, odak)
        yanit = self.uretici.sakiyus_yanitla(baglam, mesajlar)
        return yanit, self._referanslar(yanit)

    def _referanslar(self, metin: str) -> list[Ayet]:
        """Metindeki 'Whus 3:7' referanslarından kanonda gerçekten bulunanları sırasıyla döndürür."""
        bulunan: list[Ayet] = []
        gorulen: set[tuple[int, int]] = set()
        for eslesme in _REF.finditer(metin):
            anahtar = (int(eslesme.group(1)), int(eslesme.group(2)))
            if anahtar in gorulen:
                continue
            gorulen.add(anahtar)
            try:
                bulunan.append(self.depo.ayet(*anahtar))
            except BulunamadiHatasi:
                continue
            if len(bulunan) >= SOHBET_REF_SINIRI:
                break
        return bulunan
