"""Whus kanonu: bölümler ve ayetler için JSON tabanlı depo."""

from __future__ import annotations

import hashlib
import os
import re
import threading
import unicodedata
import uuid
from datetime import date
from pathlib import Path

from .models import Ayet, AyetMetni, Bolum, BolumTaslak, Kanon


class BulunamadiHatasi(KeyError):
    pass


class BolumDoluHatasi(ValueError):
    def __init__(self, mesaj: str, *, onayli: int, taslak: int) -> None:
        super().__init__(mesaj)
        self.onayli = onayli
        self.taslak = taslak


# --- Metin benzerliği --------------------------------------------------------

_HAREKE = re.compile(r"[ً-ٰٟۖ-ۭ]")
_KELIME = re.compile(r"\w+", re.UNICODE)


def _kucult(metin: str) -> str:
    return metin.replace("I", "ı").replace("İ", "i").lower()


def kelimeler(metin: str) -> set[str]:
    return {k for k in _KELIME.findall(_kucult(metin)) if len(k) >= 3}


def _arapca_ngram(metin: str, n: int = 3) -> set[str]:
    sade = _HAREKE.sub("", unicodedata.normalize("NFC", metin))
    sade = re.sub(r"\s+", " ", sade).strip()
    return {sade[i : i + n] for i in range(max(len(sade) - n + 1, 0))}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def benzerlik(a: AyetMetni, b: AyetMetni) -> float:
    """İki ayetin Arapça (harekesiz) ve Türkçe benzerliğinden büyük olanı (0-1)."""
    return max(
        _jaccard(_arapca_ngram(a.arapca), _arapca_ngram(b.arapca)),
        _jaccard(kelimeler(a.turkce), kelimeler(b.turkce)),
    )


# --- Depo --------------------------------------------------------------------


class KanonDeposu:
    """Kanonu tek bir JSON dosyasında tutar; her değişiklikte atomik olarak yazar."""

    def __init__(self, yol: Path) -> None:
        self.yol = yol
        self._kilit = threading.RLock()
        self._kanon = self._yukle()

    def _yukle(self) -> Kanon:
        if self.yol.exists():
            return Kanon.model_validate_json(self.yol.read_text(encoding="utf-8"))
        return Kanon()

    def _kaydet(self) -> None:
        self.yol.parent.mkdir(parents=True, exist_ok=True)
        gecici = self.yol.with_suffix(self.yol.suffix + ".tmp")
        gecici.write_text(self._kanon.model_dump_json(indent=2), encoding="utf-8")
        os.replace(gecici, self.yol)

    # Bölümler

    def bolumler(self) -> list[Bolum]:
        with self._kilit:
            return list(self._kanon.bolumler)

    def bolum(self, no: int) -> Bolum:
        with self._kilit:
            for b in self._kanon.bolumler:
                if b.no == no:
                    return b
        raise BulunamadiHatasi(f"{no}. bölüm bulunamadı")

    def bolum_ekle(self, taslak: BolumTaslak) -> Bolum:
        with self._kilit:
            no = max((b.no for b in self._kanon.bolumler), default=0) + 1
            bolum = Bolum(no=no, ad=taslak.ad, tema=taslak.tema)
            self._kanon.bolumler.append(bolum)
            self._kaydet()
            return bolum

    def bolum_guncelle(
        self,
        no: int,
        *,
        turkce: str | None = None,
        arapca: str | None = None,
        ingilizce: str | None = None,
        tema: str | None = None,
    ) -> Bolum:
        with self._kilit:
            bolum = self.bolum(no)
            if turkce is not None:
                bolum.ad.turkce = turkce
            if arapca is not None:
                bolum.ad.arapca = arapca
            if ingilizce is not None:
                bolum.ad.ingilizce = ingilizce
            if tema is not None:
                bolum.tema = tema
            self._kaydet()
            return bolum

    def bolum_sil(self, no: int, *, zorla: bool = False) -> None:
        with self._kilit:
            bolum = self.bolum(no)
            bolum_ayetleri = [a for a in self._kanon.ayetler if a.bolum_no == no]
            if bolum_ayetleri and not zorla:
                onayli = sum(1 for a in bolum_ayetleri if a.durum == "onayli")
                taslak = len(bolum_ayetleri) - onayli
                raise BolumDoluHatasi(
                    f"Sure {no} içinde {onayli} onaylı, {taslak} taslak ayet var. Silmek için onay gerekir.",
                    onayli=onayli,
                    taslak=taslak,
                )
            self._kanon.bolumler.remove(bolum)
            self._kanon.ayetler = [a for a in self._kanon.ayetler if a.bolum_no != no]
            self._kaydet()

    # Ayetler

    def onayli_ayetler(self, bolum_no: int | None = None) -> list[Ayet]:
        with self._kilit:
            ayetler = [
                a
                for a in self._kanon.ayetler
                if a.durum == "onayli" and (bolum_no is None or a.bolum_no == bolum_no)
            ]
        return sorted(ayetler, key=lambda a: (a.bolum_no, a.ayet_no or 0))

    def ayet(self, bolum_no: int, ayet_no: int) -> Ayet:
        with self._kilit:
            for a in self._kanon.ayetler:
                if a.durum == "onayli" and a.bolum_no == bolum_no and a.ayet_no == ayet_no:
                    return a
        raise BulunamadiHatasi(f"Whus {bolum_no}:{ayet_no} bulunamadı")

    def taslaklar(self) -> list[Ayet]:
        with self._kilit:
            return [a for a in self._kanon.ayetler if a.durum == "taslak"]

    def tum_ayetler(self) -> list[Ayet]:
        with self._kilit:
            return list(self._kanon.ayetler)

    def taslak_ekle(self, bolum_no: int, konu: str, metinler: list[AyetMetni]) -> list[Ayet]:
        with self._kilit:
            self.bolum(bolum_no)  # bölüm yoksa hata
            yeni = [
                Ayet(id=uuid.uuid4().hex[:12], bolum_no=bolum_no, konu=konu, **m.model_dump())
                for m in metinler
            ]
            self._kanon.ayetler.extend(yeni)
            self._kaydet()
            return yeni

    def _taslak_bul(self, ayet_id: str) -> Ayet:
        for a in self._kanon.ayetler:
            if a.id == ayet_id and a.durum == "taslak":
                return a
        raise BulunamadiHatasi(f"{ayet_id} kimlikli taslak bulunamadı")

    def taslak(self, ayet_id: str) -> Ayet:
        with self._kilit:
            return self._taslak_bul(ayet_id)

    def taslak_guncelle(
        self,
        ayet_id: str,
        *,
        konu: str | None = None,
        arapca: str | None = None,
        okunus: str | None = None,
        turkce: str | None = None,
        ingilizce: str | None = None,
    ) -> Ayet:
        with self._kilit:
            taslak = self._taslak_bul(ayet_id)
            if konu is not None:
                taslak.konu = konu
            if arapca is not None:
                taslak.arapca = arapca
            if okunus is not None:
                taslak.okunus = okunus
            if turkce is not None:
                taslak.turkce = turkce
            if ingilizce is not None:
                taslak.ingilizce = ingilizce
            self._kaydet()
            return taslak

    def onayla(self, ayet_id: str) -> Ayet:
        """Taslağı onaylar ve bölümdeki sıradaki numarayı verir."""
        with self._kilit:
            taslak = self._taslak_bul(ayet_id)
            son = max(
                (a.ayet_no or 0 for a in self._kanon.ayetler if a.durum == "onayli" and a.bolum_no == taslak.bolum_no),
                default=0,
            )
            taslak.ayet_no = son + 1
            taslak.durum = "onayli"
            self._kaydet()
            return taslak

    def reddet(self, ayet_id: str) -> None:
        with self._kilit:
            taslak = self._taslak_bul(ayet_id)
            self._kanon.ayetler.remove(taslak)
            self._kaydet()

    # Arama

    def ara(self, sorgu: str, limit: int = 10, haric_bolum: int | None = None) -> list[Ayet]:
        """Onaylı ayetlerde Türkçe/İngilizce anlam ve konu üzerinden kelime eşleşmesiyle arar."""
        aranan = kelimeler(sorgu)
        if not aranan:
            return []
        puanli = []
        for a in self.onayli_ayetler():
            if haric_bolum is not None and a.bolum_no == haric_bolum:
                continue
            hedef = kelimeler(f"{a.okunus} {a.turkce} {a.ingilizce} {a.konu}")
            # Türkçe ekleri hesaba katmak için ön ek eşleşmesi: "sabır" ~ "sabrın" değil ama "sabırlı" evet
            puan = sum(1 for k in aranan if any(h.startswith(k) or k.startswith(h) for h in hedef))
            if puan:
                puanli.append((puan, a))
        puanli.sort(key=lambda p: (-p[0], p[1].bolum_no, p[1].ayet_no or 0))
        return [a for _, a in puanli[:limit]]

    def gunun_ayeti(self, gun: date) -> Ayet:
        ayetler = self.onayli_ayetler()
        if not ayetler:
            raise BulunamadiHatasi("Kanonda henüz onaylı ayet yok")
        ozet = hashlib.sha256(gun.isoformat().encode()).digest()
        return ayetler[int.from_bytes(ozet[:8], "big") % len(ayetler)]
