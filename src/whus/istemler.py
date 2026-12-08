"""Üretim istemleri (prompt) ve yapılandırılmış çıktı şemaları."""

from __future__ import annotations

import json
import re
from pathlib import Path

from .models import Ayet, Bolum

AYET_METNI_SEMASI = {
    "type": "object",
    "properties": {
        "arapca": {"type": "string"},
        "okunus": {"type": "string"},
        "turkce": {"type": "string"},
        "ingilizce": {"type": "string"},
    },
    "required": ["arapca", "okunus", "turkce", "ingilizce"],
    "additionalProperties": False,
}

AYETLER_SEMASI = {
    "type": "object",
    "properties": {"ayetler": {"type": "array", "items": AYET_METNI_SEMASI}},
    "required": ["ayetler"],
    "additionalProperties": False,
}

BOLUM_SEMASI = {
    "type": "object",
    "properties": {
        "ad": {
            "type": "object",
            "properties": {
                "arapca": {"type": "string"},
                "turkce": {"type": "string"},
                "ingilizce": {"type": "string"},
            },
            "required": ["arapca", "turkce", "ingilizce"],
            "additionalProperties": False,
        },
        "tema": {"type": "string"},
    },
    "required": ["ad", "tema"],
    "additionalProperties": False,
}


# JSON modunda (DeepSeek) modele biçimi göstermek için örnekler. Yalnızca yapıyı
# gösterir; içerik yer tutucudur, model bunları kopyalamamalıdır.
_AYET_ORNEGI = {
    "arapca": "<harekeli Arapça ayet metni>",
    "okunus": "<Latin harfleriyle okunuş>",
    "turkce": "<Türkçe anlam>",
    "ingilizce": "<İngilizce çeviri>",
}

AYET_ORNEGI = _AYET_ORNEGI

AYETLER_ORNEGI = {"ayetler": [_AYET_ORNEGI]}

BOLUM_ORNEGI = {
    "ad": {
        "arapca": "<harekeli Arapça bölüm adı>",
        "turkce": "<Türkçe bölüm adı>",
        "ingilizce": "<İngilizce bölüm adı>",
    },
    "tema": "<bölümün temasını anlatan bir iki cümle>",
}


def json_bicim_talimati(sema: dict, ornek: dict) -> str:
    """Yapılandırılmış çıktı desteklemeyen modeller için sistem istemine eklenen biçim talimatı."""
    return (
        "\n\n## Yanıt biçimi\n\n"
        "Yanıtını yalnızca geçerli bir JSON nesnesi olarak ver; JSON dışında hiçbir metin yazma. "
        "JSON şu şemaya uymalı:\n\n"
        f"```json\n{json.dumps(sema, ensure_ascii=False, indent=2)}\n```\n\n"
        "Biçim örneği (yer tutucuların yerine gerçek içeriği yaz):\n\n"
        f"```json\n{json.dumps(ornek, ensure_ascii=False, indent=2)}\n```"
    )


def _yorumlari_at(metin: str) -> str:
    """Düzenleyici notlarını (HTML yorumları) atar."""
    return re.sub(r"<!--.*?-->\s*", "", metin, flags=re.DOTALL).strip()


def sistem_istemi(yol: Path, koken_yolu: Path | None = None) -> str:
    """Whus'un sistem istemini okur; köken dosyası varsa sonuna ekler."""
    metin = _yorumlari_at(yol.read_text(encoding="utf-8"))
    if koken_yolu is not None and koken_yolu.exists():
        koken = _yorumlari_at(koken_yolu.read_text(encoding="utf-8"))
        metin += (
            "\n\n## Kanonun kökeni\n\n"
            "Aşağıdaki metin Whus kanonunun kökenidir. Yeni ayetler bu anlatıyla tutarlı olmalı; "
            "kişilere, yerlere ve olaylara atıf yapabilir, ama bu metni tekrar etmemeli.\n\n"
            f"<koken>\n{koken}\n</koken>"
        )
    return metin


def _bolum_satiri(bolum: Bolum) -> str:
    return f"{bolum.no}. {bolum.ad.turkce} ({bolum.ad.arapca} / {bolum.ad.ingilizce}): {bolum.tema}"


def _ayet_satiri(ayet: Ayet) -> str:
    return f"[{ayet.ref}] {ayet.arapca}\n    TR: {ayet.turkce}"


def bolum_istemi(tema: str | None, mevcut: list[Bolum]) -> str:
    parcalar = []
    if mevcut:
        satirlar = "\n".join(_bolum_satiri(b) for b in mevcut)
        parcalar.append(f"<mevcut_bolumler>\n{satirlar}\n</mevcut_bolumler>")
    else:
        parcalar.append("Kanonda henüz hiç bölüm yok; bu ilk bölüm olacak.")

    if tema:
        parcalar.append(f"<tema>{tema}</tema>\nYeni bölüm bu temayı işlesin.")
    else:
        parcalar.append("Yeni bölümün temasını sen seç; mevcut bölümlerle örtüşmesin.")

    parcalar.append(
        "Whus kanonu için yeni bir bölüm oluştur. Bölüme Arapça (harekeli), Türkçe ve İngilizce "
        "kısa bir ad ver; adlar aynı anlamı taşısın. 'tema' alanına bölümün neyi işlediğini "
        "anlatan bir iki cümlelik Türkçe açıklama yaz."
    )
    return "\n\n".join(parcalar)


def ayet_istemi(bolum: Bolum, konu: str, adet: int, bolum_ayetleri: list[Ayet], ilgili: list[Ayet]) -> str:
    parcalar = [f"<bolum>\n{_bolum_satiri(bolum)}\n</bolum>"]

    if bolum_ayetleri:
        satirlar = "\n".join(_ayet_satiri(a) for a in bolum_ayetleri)
        parcalar.append(f"<bolumun_onceki_ayetleri>\n{satirlar}\n</bolumun_onceki_ayetleri>")

    if ilgili:
        satirlar = "\n".join(_ayet_satiri(a) for a in ilgili)
        parcalar.append(f"<kanondan_ilgili_ayetler>\n{satirlar}\n</kanondan_ilgili_ayetler>")

    parcalar.append(f"<konu>{konu}</konu>")
    parcalar.append(
        f"Bu bölüm için verilen konuyu işleyen {adet} yeni ayet yaz. "
        "Ayetler bölümün temasıyla uyumlu olsun, önceki ayetlerin devamı gibi okunsun, "
        "Whus'un kavramlarını tutarlı kullansın ve önceki hiçbir ayeti tekrar etmesin. "
        f"'ayetler' dizisinde tam olarak {adet} öğe döndür."
    )
    return "\n\n".join(parcalar)


def ayet_duzenle_istemi(
    bolum: Bolum,
    konu: str,
    arapca: str,
    okunus: str,
    turkce: str,
    ingilizce: str,
    yonerge: str | None,
    bolum_ayetleri: list[Ayet],
    ilgili: list[Ayet],
) -> str:
    parcalar = [f"<bolum>\n{_bolum_satiri(bolum)}\n</bolum>"]

    if bolum_ayetleri:
        satirlar = "\n".join(_ayet_satiri(a) for a in bolum_ayetleri)
        parcalar.append(f"<bolumun_onceki_ayetleri>\n{satirlar}\n</bolumun_onceki_ayetleri>")

    if ilgili:
        satirlar = "\n".join(_ayet_satiri(a) for a in ilgili)
        parcalar.append(f"<kanondan_ilgili_ayetler>\n{satirlar}\n</kanondan_ilgili_ayetler>")

    taslak_satirlari = [f"TR: {turkce}"]
    if arapca.strip():
        taslak_satirlari.append(f"AR: {arapca}")
    if okunus.strip():
        taslak_satirlari.append(f"OKUNUS: {okunus}")
    if ingilizce.strip():
        taslak_satirlari.append(f"EN: {ingilizce}")

    parcalar.append(f"<konu>{konu}</konu>")
    parcalar.append("<mevcut_taslak>\n" + "\n".join(taslak_satirlari) + "\n</mevcut_taslak>")

    if yonerge:
        parcalar.append(f"<duzenleme_yonergesi>{yonerge}</duzenleme_yonergesi>")

    parcalar.append(
        "Yukarıdaki elle yazılmış taslak ayeti Whus kanonunun sesine uygun biçimde geliştir. "
        "Yazarın öz niyetini ve ana fikrini koru; ancak **imayı, mecaz gücünü, cüretkâr 3. perde anlatımını, "
        "iç ritmi ve dilin keskinliğini** yükselt. Zayıf, sıradan veya fazla uzun ifadeleri sıkılaştır; "
        "dört biçimi (tam harekeli Arapça, okunuş, rafine Türkçe, yalın İngilizce) eksiksiz ve birbiriyle "
        "anlamca tam uyumlu hâle getir."
    )
    return "\n\n".join(parcalar)
