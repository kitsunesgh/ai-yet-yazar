"""Üretici ile kanonu birleştiren iş mantığı."""

from __future__ import annotations

from .kanon import KanonDeposu, benzerlik
from .models import Ayet, AyetMetni, Bolum
from .uretici import Uretici

BENZERLIK_ESIGI = 0.6
BOLUM_BAGLAM_SINIRI = 30
CEVIR_BAGLAM_SINIRI = 5
ILGILI_BAGLAM_SINIRI = 8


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
