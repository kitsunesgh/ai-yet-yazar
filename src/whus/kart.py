"""Onaylı ayetler için paylaşılabilir SVG kart üretimi.

Kart, atölye ile aynı koyu kâğıt / pirinç paletini kullanır. Bütün metinler
ortalanır (``text-anchor="middle"``); böylece Arapça satırlar sağdan-sola
yönde de kartın dışına taşmaz. SVG ``<img>`` içinde gösterildiğinde web fontları
yüklenmediği için yalnızca sistemde bulunan yazı tipleri kullanılır ve satırlar
yaklaşık piksel genişliğine göre kırılır.
"""

from __future__ import annotations

import html
import unicodedata

from .models import Ayet, Bolum

GENISLIK = 1000
KENAR = 80
METIN_GENISLIGI = GENISLIK - 2 * KENAR
ORTA = GENISLIK // 2

SERIF = "Georgia, 'Times New Roman', 'Noto Serif', serif"
ARAPCA_FONT = "'Amiri', 'Noto Naskh Arabic', 'Traditional Arabic', 'Arabic Typesetting', 'Times New Roman', serif"
SANS = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def _karakter_genisligi(ch: str) -> float:
    """Bir karakterin yazı boyutuna oranla yaklaşık genişliği."""
    if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me", "Cf"):
        return 0.0  # harekeler ve görünmez işaretler yer kaplamaz
    if ch == " ":
        return 0.28
    if ch in "iıl.,;:'!|ʿʾ’":
        return 0.3
    if ch in "mwMWŞĞ—":
        return 0.85
    if ch.isupper():
        return 0.66
    if "؀" <= ch <= "ۿ":
        return 0.5
    return 0.52


def _metin_genisligi(metin: str, boyut: float) -> float:
    return sum(_karakter_genisligi(c) for c in metin) * boyut


def _satirlara_bol(metin: str, boyut: float, maks_satir: int, genislik: float = METIN_GENISLIGI) -> list[str]:
    """Metni verilen piksel genişliğine sığacak satırlara böler."""
    kelimeler = " ".join(metin.split()).split(" ")
    satirlar: list[str] = []
    mevcut = ""
    for kelime in kelimeler:
        if not kelime:
            continue
        aday = f"{mevcut} {kelime}" if mevcut else kelime
        if mevcut and _metin_genisligi(aday, boyut) > genislik:
            satirlar.append(mevcut)
            mevcut = kelime
        else:
            mevcut = aday
    if mevcut:
        satirlar.append(mevcut)
    if not satirlar:
        return []
    if len(satirlar) > maks_satir:
        satirlar = satirlar[:maks_satir]
        son = satirlar[-1].rstrip(" .,;:")
        while son and _metin_genisligi(son + "…", boyut) > genislik:
            son = son.rsplit(" ", 1)[0] if " " in son else son[:-1]
        satirlar[-1] = son + "…"
    return satirlar


def _kisalt(metin: str, boyut: float, genislik: float) -> str:
    metin = " ".join(metin.split())
    if _metin_genisligi(metin, boyut) <= genislik:
        return metin
    while metin and _metin_genisligi(metin + "…", boyut) > genislik:
        metin = metin[:-1]
    return metin.rstrip(" .,;:") + "…"


def _blok(
    satirlar: list[str],
    y: float,
    satir_yuksekligi: float,
    sinif: str,
    ek: str = "",
) -> tuple[list[str], float]:
    """Satırları ortalanmış ``<text>`` öğelerine çevirir; ``y`` ilk satırın taban çizgisidir."""
    elemanlar = []
    for satir in satirlar:
        elemanlar.append(
            f'<text x="{ORTA}" y="{y:.0f}" class="{sinif}" text-anchor="middle"{ek}>{html.escape(satir)}</text>'
        )
        y += satir_yuksekligi
    return elemanlar, y - satir_yuksekligi


DILLER: tuple[str, ...] = ("arapca", "okunus", "turkce", "ingilizce")

# (yazı boyutu, satır yüksekliği, en fazla satır, CSS sınıfı)
_ANA_STIL = {
    "arapca": (36, 60, 5, "ana-arapca"),
    "okunus": (24, 36, 5, "ana-okunus"),
    "turkce": (29, 42, 6, "ana-metin"),
    "ingilizce": (28, 41, 6, "ana-metin"),
}
_IKINCIL_STIL = {
    "arapca": (27, 46, 4, "arapca"),
    "okunus": (17, 27, 3, "okunus"),
    "turkce": (22, 33, 5, "turkce"),
    "ingilizce": (18, 28, 4, "ingilizce"),
}


def kart_dillerini_coz(diller: list[str] | None, ana: str | None) -> tuple[list[str], str]:
    """Seçilen dilleri sabit sıraya koyar ve ana dili belirler.

    Bilinmeyen dil ya da boş seçim ``ValueError`` verir. Ana dil seçimde yoksa
    seçilen ilk dil ana dil olur.
    """
    if diller is None:
        secilen = list(DILLER)
    else:
        temiz = [d.strip().lower() for d in diller if d.strip()]
        bilinmeyen = [d for d in temiz if d not in DILLER]
        if bilinmeyen:
            raise ValueError(f"Bilinmeyen dil: {', '.join(bilinmeyen)}")
        secilen = [d for d in DILLER if d in temiz]
        if not secilen:
            raise ValueError("En az bir dil seçilmeli.")
    if ana is not None:
        ana = ana.strip().lower()
        if ana not in DILLER:
            raise ValueError(f"Bilinmeyen ana dil: {ana}")
    if ana not in secilen:
        ana = secilen[0]
    return secilen, ana


def _ayrac(y: float) -> str:
    return (
        f'<g transform="translate({ORTA} {y:.0f})">'
        '<line x1="-90" y1="0" x2="-14" y2="0" class="cizgi"/>'
        '<rect x="-5" y="-5" width="10" height="10" transform="rotate(45)" class="elmas"/>'
        '<line x1="14" y1="0" x2="90" y2="0" class="cizgi"/></g>'
    )


def ayet_karti_svg(
    ayet: Ayet,
    bolum: Bolum,
    diller: list[str] | None = None,
    ana: str | None = None,
) -> str:
    """Bir ayeti atölye temalı SVG kartına dönüştürür.

    ``diller`` karta girecek biçimleri (arapca, okunus, turkce, ingilizce), ``ana``
    en büyük ve en üstte gösterilecek olanı seçer. Okunuş, Arapça ana dilken onun
    hemen altında durur.
    """
    secilen, ana = kart_dillerini_coz(diller, ana)
    ref_metni = ayet.ref or f"Whus {ayet.bolum_no}:{ayet.ayet_no or '?'}"
    ref = html.escape(ref_metni)
    bolum_adi = html.escape(_kisalt(f"{bolum.ad.turkce} · {bolum.ad.ingilizce}", 15, METIN_GENISLIGI))
    konu = html.escape(_kisalt(ayet.konu or "", 13, METIN_GENISLIGI - 40)) if ayet.konu else ""

    # Ana grup: ana dil (Arapçaysa okunuşu da yanına alır); kalanlar ayraçtan sonra.
    ana_grup = [(ana, _ANA_STIL[ana])]
    if ana == "arapca" and "okunus" in secilen:
        ana_grup.append(("okunus", _IKINCIL_STIL["okunus"]))
    kullanilan = {d for d, _ in ana_grup}
    ikinci_grup = [(d, _IKINCIL_STIL[d]) for d in secilen if d not in kullanilan]

    ogeler: list[str] = []
    y = 196.0  # başlık bölümünün altı

    def yerlestir(grup: list[tuple[str, tuple[int, int, int, str]]], y: float) -> float:
        for i, (dil, (boyut, satir_yuk, maks, sinif)) in enumerate(grup):
            satirlar = _satirlara_bol(getattr(ayet, dil) or "", boyut, maks_satir=maks)
            if not satirlar:
                continue
            if i:
                y += 24
            y += boyut
            ek = ' direction="rtl"' if dil == "arapca" else ""
            parca, y = _blok(satirlar, y, satir_yuk, sinif, ek)
            ogeler.extend(parca)
            y += satir_yuk - boyut  # son satırın alt payı
        return y

    y = yerlestir(ana_grup, y + 12)
    if ikinci_grup:
        y += 30
        ogeler.append(_ayrac(y))
        y += 30
        y = yerlestir(ikinci_grup, y)

    alt_baslangic = y + 46
    yukseklik = int(max(620, alt_baslangic + 92))
    alt_cizgi = yukseklik - 92
    alt_y = yukseklik - 56

    konu_svg = ""
    if konu:
        # Konu, imzanın altında tek satır olarak durur.
        konu_svg = f'<text x="{ORTA}" y="{alt_y + 24}" class="konu" text-anchor="middle">{konu}</text>'
        yukseklik += 18

    govde = "\n  ".join(ogeler)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{GENISLIK}" height="{yukseklik}" viewBox="0 0 {GENISLIK} {yukseklik}" role="img" aria-label="{ref}">
  <defs>
    <radialGradient id="zemin" cx="50%" cy="0%" r="95%">
      <stop offset="0%" stop-color="#221f1a"/>
      <stop offset="60%" stop-color="#16140f"/>
      <stop offset="100%" stop-color="#100f0c"/>
    </radialGradient>
    <linearGradient id="pirinc" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#c99d4c" stop-opacity="0"/>
      <stop offset="50%" stop-color="#c99d4c" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#c99d4c" stop-opacity="0"/>
    </linearGradient>
    <style>
      .ref {{ font: 600 30px {SERIF}; fill: #e2bd73; letter-spacing: 0.04em; }}
      .ust {{ font: 600 13px {SANS}; fill: #c99d4c; letter-spacing: 0.32em; }}
      .bolum {{ font: italic 400 16px {SERIF}; fill: #9a8f7e; }}
      .ana-arapca {{ font: 400 36px {ARAPCA_FONT}; fill: #f3ebdc; }}
      .ana-okunus {{ font: italic 400 24px {SERIF}; fill: #ece2cf; }}
      .ana-metin {{ font: 400 29px {SERIF}; fill: #f5efe4; }}
      .arapca {{ font: 400 27px {ARAPCA_FONT}; fill: #ddd3c2; }}
      .okunus {{ font: italic 400 17px {SERIF}; fill: #b5a993; }}
      .turkce {{ font: 400 22px {SERIF}; fill: #e6dfd2; }}
      .ingilizce {{ font: 400 18px {SERIF}; fill: #988e7f; }}
      .imza {{ font: 600 12px {SANS}; fill: #8b8172; letter-spacing: 0.34em; }}
      .konu {{ font: italic 400 13px {SERIF}; fill: #6f675b; }}
      .cizgi {{ stroke: #c99d4c; stroke-opacity: 0.55; stroke-width: 1; }}
      .elmas {{ fill: none; stroke: #c99d4c; stroke-width: 1.2; }}
    </style>
  </defs>
  <rect width="{GENISLIK}" height="{yukseklik}" fill="url(#zemin)"/>
  <rect x="22" y="22" width="{GENISLIK - 44}" height="{yukseklik - 44}" fill="none" stroke="#c99d4c" stroke-opacity="0.32" stroke-width="1"/>
  <rect x="30" y="30" width="{GENISLIK - 60}" height="{yukseklik - 60}" fill="none" stroke="#c99d4c" stroke-opacity="0.12" stroke-width="1"/>
  <text x="{ORTA}" y="88" class="ust" text-anchor="middle">WHUS KANONU</text>
  <text x="{ORTA}" y="134" class="ref" text-anchor="middle">{ref}</text>
  <text x="{ORTA}" y="164" class="bolum" text-anchor="middle">{bolum_adi}</text>
  <rect x="{ORTA - 160}" y="190" width="320" height="1" fill="url(#pirinc)"/>
  {govde}
  <rect x="{KENAR}" y="{alt_cizgi}" width="{METIN_GENISLIGI}" height="1" fill="url(#pirinc)" opacity="0.6"/>
  <text x="{ORTA}" y="{alt_y}" class="imza" text-anchor="middle">◆  WHUS  ◆</text>
  {konu_svg}
</svg>
"""
