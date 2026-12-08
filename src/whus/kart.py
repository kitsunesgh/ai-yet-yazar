"""Onaylı ayetler için paylaşılabilir SVG kart üretimi."""

from __future__ import annotations

import html
import textwrap

from .models import Ayet, Bolum


def _satirlara_bol(metin: str, genislik: int, maks_satir: int = 4) -> list[str]:
    satirlar = textwrap.wrap(metin.strip(), width=genislik, break_long_words=True)
    if not satirlar:
        return [""]
    if len(satirlar) > maks_satir:
        satirlar = satirlar[:maks_satir]
        satirlar[-1] = satirlar[-1].rstrip(".") + "…"
    return satirlar


def _metin_blok(
    satirlar: list[str],
    x: int,
    baslangic_y: int,
    satir_yuksekligi: int,
    sinif: str,
    ek_ozellik: str = "",
) -> tuple[str, int]:
    elemanlar = []
    y = baslangic_y
    for satir in satirlar:
        elemanlar.append(
            f'<text x="{x}" y="{y}" class="{sinif}" {ek_ozellik}>{html.escape(satir)}</text>'
        )
        y += satir_yuksekligi
    return "\n  ".join(elemanlar), y


def ayet_karti_svg(ayet: Ayet, bolum: Bolum) -> str:
    """Bir ayeti dört biçimiyle birlikte koyu temalı SVG kartına dönüştürür."""
    ref = html.escape(ayet.ref or f"Whus {ayet.bolum_no}:{ayet.ayet_no or '?'}")
    bolum_adi = html.escape(f"{bolum.ad.turkce} · {bolum.ad.ingilizce}")

    arapca_satirlar = _satirlara_bol(ayet.arapca, genislik=46, maks_satir=3)
    okunus_satirlar = _satirlara_bol(ayet.okunus, genislik=64, maks_satir=3)
    turkce_satirlar = _satirlara_bol(ayet.turkce, genislik=62, maks_satir=4)
    ingilizce_satirlar = _satirlara_bol(ayet.ingilizce, genislik=64, maks_satir=4)

    y = 112
    arapca_svg, y = _metin_blok(
        arapca_satirlar,
        x=744,
        baslangic_y=y,
        satir_yuksekligi=36,
        sinif="arapca",
        ek_ozellik='text-anchor="end" direction="rtl"',
    )
    y += 10
    okunus_svg, y = _metin_blok(okunus_satirlar, x=56, baslangic_y=y, satir_yuksekligi=24, sinif="okunus")
    y += 14
    turkce_svg, y = _metin_blok(turkce_satirlar, x=56, baslangic_y=y, satir_yuksekligi=26, sinif="turkce")
    y += 10
    ingilizce_svg, y = _metin_blok(ingilizce_satirlar, x=56, baslangic_y=y, satir_yuksekligi=24, sinif="ingilizce")

    yukseklik = max(400, y + 48)
    alt_y = yukseklik - 26

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{yukseklik}" viewBox="0 0 800 {yukseklik}" role="img" aria-label="{ref}">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f1419"/>
      <stop offset="100%" stop-color="#17202a"/>
    </linearGradient>
    <style>
      .baslik {{ font: 600 15px 'Segoe UI', system-ui, sans-serif; fill: #d4af37; letter-spacing: 0.08em; }}
      .bolum {{ font: 400 13px 'Segoe UI', system-ui, sans-serif; fill: #8fa3b8; }}
      .arapca {{ font: 600 24px 'Amiri', 'Traditional Arabic', 'Segoe UI', serif; fill: #f5f1e6; }}
      .okunus {{ font: italic 15px 'Segoe UI', system-ui, sans-serif; fill: #b8c4d0; }}
      .turkce {{ font: 500 17px 'Segoe UI', system-ui, sans-serif; fill: #eef2f6; }}
      .ingilizce {{ font: 400 15px 'Segoe UI', system-ui, sans-serif; fill: #9fb0c2; }}
      .alt {{ font: 500 12px 'Segoe UI', system-ui, sans-serif; fill: #6c7f93; }}
    </style>
  </defs>
  <rect width="800" height="{yukseklik}" rx="18" fill="url(#bg)"/>
  <rect x="16" y="16" width="768" height="{yukseklik - 32}" rx="12" fill="none" stroke="#d4af37" stroke-opacity="0.28" stroke-width="1.2"/>
  <text x="56" y="56" class="baslik">{ref}</text>
  <text x="744" y="56" class="bolum" text-anchor="end">{bolum_adi}</text>
  <line x1="56" y1="74" x2="744" y2="74" stroke="#d4af37" stroke-opacity="0.22" stroke-width="1"/>
  {arapca_svg}
  {okunus_svg}
  {turkce_svg}
  {ingilizce_svg}
  <line x1="56" y1="{alt_y - 20}" x2="744" y2="{alt_y - 20}" stroke="#ffffff" stroke-opacity="0.08" stroke-width="1"/>
  <text x="56" y="{alt_y}" class="alt">WHUS KANON</text>
  <text x="744" y="{alt_y}" class="alt" text-anchor="end">Konu: {html.escape(ayet.konu)}</text>
</svg>
"""
