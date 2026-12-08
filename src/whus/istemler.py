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

SURE_CEVIR_SEMASI = {
    "type": "object",
    "properties": {
        "ad": BOLUM_SEMASI["properties"]["ad"],
        "tema": {"type": "string"},
        "ayetler": {"type": "array", "items": AYET_METNI_SEMASI},
    },
    "required": ["ad", "tema", "ayetler"],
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

SURE_CEVIR_ORNEGI = {
    "ad": BOLUM_ORNEGI["ad"],
    "tema": BOLUM_ORNEGI["tema"],
    "ayetler": [_AYET_ORNEGI],
}

AGIZ_TALIMATLARI: dict[str, str] = {
    "ilahi": (
        "Anlatım ağzı: **İlahi Anlatıcı (3. Perde)**. "
        "Whus'tan her zaman üçüncü şahısla ('Whus' ya da 'O') bahset; olayları ve hükümleri "
        "dışarıdan, destansı, keskin ve cüretkâr bir üçüncü perde bakışıyla aktar."
    ),
    "yaratici": (
        "Anlatım ağzı: **Yaratıcı Ağzı (Whus — Azamet Çoğulu ve 3. Şahsa Geçiş)**. "
        "Bu özel çeviri modunda sıradan tekil 'Ben' zamirini kullanma; bunun yerine kudretli "
        "azamet çoğulu ('Biz size...', 'Şüphesiz Biz...', 'Biz suyu ikiye böldük...') ile "
        "yaratıcının kendinden görkemli biçimde üçüncü şahıs gibi bahsettiği iltifat üslubunu "
        "('O ki âlemlerin Rabbi olan Whus...', 'O, sizin inancınıza muhtaç değildir', "
        "'Şüphesiz Whus kibri ilk damlada kırandır') birlikte ve ustaca kullan. "
        "Hükmü doğrudan gökten inen kesin, cüretkâr ve sarsıcı bir vahiy ritmiyle kur."
    ),
    "peygamber": (
        "Anlatım ağzı: **Peygamber Ağzı (Sakiyus)**. "
        "Doğrudan Whus'un peygamberi Sakiyus'un gözünden ve cüretkâr sesiyle konuş; tanıklığını, "
        "Sepoya'ya, Tarsius'a veya insanlara seslenişini birinci şahısla aktarırken yaratıcıdan "
        "daima 'Whus', 'O' ya da 'âlemlerin Rabbi olan Whus' diye üçüncü şahısla bahset."
    ),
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


def _koken_sozlugu(koken_yolu: Path | None) -> str:
    """Köken dosyasından yalnızca kısa kişiler/yerler referans dizinini çıkarır."""
    if koken_yolu is None or not koken_yolu.exists():
        return ""
    metin = _yorumlari_at(koken_yolu.read_text(encoding="utf-8"))
    satirlar = metin.splitlines()
    for i, satir in enumerate(satirlar):
        if satir.startswith("## ") and satir.lstrip("#").strip().lower().startswith("kişiler"):
            return "\n".join(satirlar[i:]).strip()
    return ""


def cevir_sistem_istemi(yol: Path, koken_yolu: Path | None = None) -> str:
    """Metni sureye/ayetlere çevirirken bağlamı şişirmeyen, kaynağa kilitli sistem istemi."""
    metin = _yorumlari_at(yol.read_text(encoding="utf-8"))
    metin += (
        "\n\n## Metin çevirme kuralı (öncelikli)\n\n"
        "Bu istekte kullanıcının verdiği `<kaynak_metin>` içeriğini ayet diline çeviriyorsun. "
        "YALNIZCA `<kaynak_metin>` içindeki olaya, kişilere, imgelere ve anlama bağlı kal. "
        "Başka bir kıssaya, ilgisiz karakterlere ya da genel su/damla klişelerine KESİNLİKLE sapma."
    )
    sozluk = _koken_sozlugu(koken_yolu)
    if sozluk:
        metin += (
            "\n\n## Kısa ad ve yer sözlüğü (yalnızca tutarlılık için)\n\n"
            "Aşağıdaki sözlük yalnızca `<kaynak_metin>` içinde geçen adları ve yerleri doğru kullanmak içindir; "
            "kaynak metinde geçmeyen olayları ayetlere sokma.\n\n"
            f"<koken_sozlugu>\n{sozluk}\n</koken_sozlugu>"
        )
    return metin


def sakiyus_sistem_istemi(yol: Path, koken_yolu: Path | None = None) -> str:
    """Ana sayfadaki Sakiyus asistanının sistem istemi; köken metni sonuna eklenir."""
    metin = _yorumlari_at(yol.read_text(encoding="utf-8"))
    if koken_yolu is not None and koken_yolu.exists():
        koken = _yorumlari_at(koken_yolu.read_text(encoding="utf-8"))
        metin += (
            "\n\n## Kanonun kökeni\n\n"
            "Aşağıdaki anlatı senin hayatın ve Whus kanonunun kökenidir. Sorulara buna sadık kalarak cevap ver.\n\n"
            f"<koken>\n{koken}\n</koken>"
        )
    return metin


def sakiyus_baglami(bolumler: list[Bolum], ilgili: list[Ayet], odak: Ayet | None) -> str:
    """Sohbetin sistem istemine eklenen kanon bağlamı: sureler, ilgili ayetler, odak ayet."""
    parcalar = ["\n\n## Kanonun şu anki hâli"]
    if bolumler:
        parcalar.append("<sureler>\n" + "\n".join(_bolum_satiri(b) for b in bolumler) + "\n</sureler>")
    else:
        parcalar.append("Kanonda henüz sure yok.")

    if ilgili:
        satirlar = "\n".join(f"[{a.ref}] {a.turkce} (konu: {a.konu})" for a in ilgili)
        parcalar.append(
            "Okurun sorusuyla ilgili olabilecek onaylı ayetler. Yalnızca bunlara referans verebilirsin:\n"
            f"<kanon>\n{satirlar}\n</kanon>"
        )
    else:
        parcalar.append("<kanon>\nBu soruyla eşleşen onaylı ayet bulunamadı; referans verme.\n</kanon>")

    if odak is not None:
        parcalar.append(
            "Okur şu ayeti soruyor:\n"
            f"<odak_ayet>\n[{odak.ref}] {odak.arapca}\nOKUNUŞ: {odak.okunus}\nTR: {odak.turkce}\n"
            f"EN: {odak.ingilizce}\nKONU: {odak.konu}\n</odak_ayet>"
        )
    return "\n\n".join(parcalar)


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


def koken_bolumleri(yol: Path | None) -> list[dict[str, str]]:
    """Köken dosyasındaki ## ve ### anlatı bölümlerini seçilebilir parçalar olarak ayırır."""
    if yol is None or not yol.exists():
        return []
    metin = _yorumlari_at(yol.read_text(encoding="utf-8"))
    satirlar = metin.splitlines()
    bolumler: list[dict[str, str]] = []
    baslik: str | None = None
    govde: list[str] = []
    atla = False

    def kaydet() -> None:
        if baslik is None or atla:
            return
        icerik = "\n".join(govde).strip()
        if len(icerik) >= 20:
            bolumler.append({"baslik": baslik, "metin": icerik})

    for satir in satirlar:
        if satir.startswith("## ") or satir.startswith("### "):
            kaydet()
            yeni_baslik = satir.lstrip("#").strip()
            if satir.startswith("## ") and yeni_baslik.lower().startswith("kişiler"):
                baslik = None
                govde = []
                atla = True
                continue
            if satir.startswith("## "):
                atla = False
            if not atla:
                baslik = yeni_baslik
                govde = []
        elif baslik is not None and not atla:
            govde.append(satir)

    kaydet()
    return bolumler


def metin_cevir_istemi(
    metin: str,
    agiz: str,
    adet: int,
    mevcut_bolumler: list[Bolum],
    hedef_bolum: Bolum | None,
    bolum_ayetleri: list[Ayet],
    konu: str | None = None,
) -> str:
    parcalar: list[str] = []
    if hedef_bolum is not None:
        parcalar.append(f"<bolum>\n{_bolum_satiri(hedef_bolum)}\n</bolum>")
        if bolum_ayetleri:
            satirlar = "\n".join(_ayet_satiri(a) for a in bolum_ayetleri)
            parcalar.append(
                "<son_ayetler_yalnizca_uslup_icin>\n"
                f"{satirlar}\n"
                "</son_ayetler_yalnizca_uslup_icin>"
            )
    elif mevcut_bolumler:
        satirlar = "\n".join(f"{b.no}. {b.ad.turkce}" for b in mevcut_bolumler)
        parcalar.append(f"<mevcut_sure_adlari>\n{satirlar}\n</mevcut_sure_adlari>")

    if konu and konu.strip():
        parcalar.append(f"<odak_konu>{konu.strip()}</odak_konu>")

    parcalar.append(f"<anlatim_agzi>\n{AGIZ_TALIMATLARI[agiz]}\n</anlatim_agzi>")
    parcalar.append(f"<kaynak_metin>\n{metin.strip()}\n</kaynak_metin>")

    if hedef_bolum is None:
        parcalar.append(
            f"YALNIZCA yukarıdaki `<kaynak_metin>` içeriğini temel alarak Whus kanonu için **yeni bir sure** ve "
            f"bu metni ayet diline dönüştüren tam olarak **{adet} ayet** oluştur. "
            "Başka bir olaya, başka bir kıssaya ya da genel su/damla klişelerine sapma; her ayet doğrudan "
            "`<kaynak_metin>` içindeki anlamı, kişileri ve sahneyi işlemelidir. "
            "Sureye Arapça (harekeli), Türkçe ve İngilizce kısa, çarpıcı bir ad ve bir-iki cümlelik 'tema' yaz. "
            "Ayetler seçilen `<anlatim_agzi>` kuralına kesin biçimde uysun. "
            f"'ayetler' dizisinde tam olarak {adet} öğe döndür."
        )
    else:
        parcalar.append(
            f"YALNIZCA yukarıdaki `<kaynak_metin>` içeriğini temel alarak seçili sureye eklenmek üzere tam olarak **{adet} ayet** yaz. "
            "Önceki ayetler yalnızca üslup ve tekrar etmemek için verilmiştir; onların konusuna sapma. "
            "Her ayet doğrudan `<kaynak_metin>` içindeki olayı, kişileri ve fikri seçilen `<anlatim_agzi>` "
            "kuralıyla cüretkâr, imgeli ve ritmik ayet diline çevirmelidir. "
            f"'ayetler' dizisinde tam olarak {adet} öğe döndür."
        )
    return "\n\n".join(parcalar)
