"""Whus REST API."""

from __future__ import annotations

import secrets
import threading
import time
from collections import defaultdict, deque
from datetime import date

import anthropic
import openai
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from . import __version__, istemler
from .config import PROJE_KOKU, Ayarlar, ayarlari_yukle

KISI_GORSELLERI = PROJE_KOKU / "static" / "kisiler"
from .kanon import BolumDoluHatasi, BulunamadiHatasi, KanonDeposu
from .kart import ayet_karti_svg
from .models import (
    Ayet,
    AyetIstek,
    AyetMetni,
    BolumDetay,
    BolumGuncelleIstek,
    BolumIstek,
    BolumOzet,
    ElleAyetIstek,
    KokenBolumu,
    MetinCevirIstek,
    SakiyusIstek,
    SakiyusYaniti,
    SureCevirYaniti,
    TaslakDuzenleIstek,
    TaslakGuncelleIstek,
    UretimYaniti,
)
from .servis import WhusServisi
from .uretici import Uretici, UretimHatasi, uretici_olustur
from .anasayfa import ANASAYFA_HTML
from .web import WEB_HTML


class DakikaSiniri:
    """İstemci başına (IP) dakikalık istek sınırı; herkese açık sohbet ucunu kötüye kullanıma karşı korur."""

    def __init__(self, sinir: int, pencere: float = 60.0) -> None:
        self.sinir = sinir
        self.pencere = pencere
        self._kayit: dict[str, deque[float]] = defaultdict(deque)
        self._kilit = threading.Lock()

    def izin_ver(self, anahtar: str) -> bool:
        if self.sinir <= 0:
            return True
        simdi = time.monotonic()
        with self._kilit:
            kuyruk = self._kayit[anahtar]
            while kuyruk and simdi - kuyruk[0] > self.pencere:
                kuyruk.popleft()
            if len(kuyruk) >= self.sinir:
                return False
            kuyruk.append(simdi)
            return True


def create_app(
    ayarlar: Ayarlar | None = None,
    depo: KanonDeposu | None = None,
    uretici: Uretici | None = None,
) -> FastAPI:
    ayarlar = ayarlar or ayarlari_yukle()
    depo = depo or KanonDeposu(ayarlar.kanon_yolu)
    uretici = uretici or uretici_olustur(ayarlar)
    servis = WhusServisi(depo, uretici)
    sohbet_siniri = DakikaSiniri(ayarlar.sohbet_dakika_siniri)

    app = FastAPI(
        title="Whus API",
        version=__version__,
        description="Whus'un ayetleri: Arapça asıl metin, okunuş, Türkçe anlam ve İngilizce çeviri.",
    )

    # Ana sayfadaki kişi portreleri (sakiyus.jpg, kaelen.jpg). Dosya yoksa sayfa baş harfe düşer.
    app.mount("/kisiler", StaticFiles(directory=KISI_GORSELLERI, check_dir=False), name="kisiler")

    def yazma_yetkisi(x_api_key: str | None = Header(default=None)) -> None:
        if ayarlar.api_anahtari is None:
            return
        if x_api_key is None or not secrets.compare_digest(x_api_key, ayarlar.api_anahtari):
            raise HTTPException(status_code=401, detail="Geçerli bir X-API-Key başlığı gerekli")

    # --- Hata eşlemeleri -----------------------------------------------------

    @app.exception_handler(BulunamadiHatasi)
    async def _bulunamadi(_: Request, hata: BulunamadiHatasi) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": hata.args[0]})

    @app.exception_handler(BolumDoluHatasi)
    async def _bolum_dolu(_: Request, hata: BolumDoluHatasi) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={"detail": str(hata), "onayli": hata.onayli, "taslak": hata.taslak},
        )

    @app.exception_handler(UretimHatasi)
    async def _uretim(_: Request, hata: UretimHatasi) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(hata)})

    @app.exception_handler(anthropic.AuthenticationError)
    async def _kimlik(_: Request, __: anthropic.AuthenticationError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": "Claude API kimlik doğrulaması başarısız; anahtarı kontrol edin"})

    @app.exception_handler(anthropic.RateLimitError)
    async def _limit(_: Request, __: anthropic.RateLimitError) -> JSONResponse:
        return JSONResponse(status_code=429, content={"detail": "Claude API istek sınırına ulaşıldı; biraz sonra tekrar deneyin"})

    @app.exception_handler(anthropic.APIStatusError)
    async def _api_durum(_: Request, hata: anthropic.APIStatusError) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": f"Claude API hatası ({hata.status_code})"})

    @app.exception_handler(anthropic.APIConnectionError)
    async def _baglanti(_: Request, __: anthropic.APIConnectionError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": "Claude API'ye bağlanılamadı"})

    @app.exception_handler(anthropic.AnthropicError)
    async def _anthropic(_: Request, hata: anthropic.AnthropicError) -> JSONResponse:
        # Örn. hiç kimlik bilgisi bulunamadığında istemci bu hatayı verir.
        return JSONResponse(status_code=503, content={"detail": f"Claude API kullanılamıyor: {hata}"})

    # DeepSeek (OpenAI uyumlu istemci) hataları
    @app.exception_handler(openai.AuthenticationError)
    async def _ds_kimlik(_: Request, __: openai.AuthenticationError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": "DeepSeek API kimlik doğrulaması başarısız; DEEPSEEK_API_KEY'i kontrol edin"})

    @app.exception_handler(openai.RateLimitError)
    async def _ds_limit(_: Request, __: openai.RateLimitError) -> JSONResponse:
        return JSONResponse(status_code=429, content={"detail": "DeepSeek API istek sınırına ulaşıldı ya da bakiye yetersiz; biraz sonra tekrar deneyin"})

    @app.exception_handler(openai.APIStatusError)
    async def _ds_durum(_: Request, hata: openai.APIStatusError) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": f"DeepSeek API hatası ({hata.status_code})"})

    @app.exception_handler(openai.APIConnectionError)
    async def _ds_baglanti(_: Request, __: openai.APIConnectionError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": "DeepSeek API'ye bağlanılamadı"})

    @app.exception_handler(openai.OpenAIError)
    async def _ds_genel(_: Request, hata: openai.OpenAIError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": f"DeepSeek API kullanılamıyor: {hata}"})

    # --- Uç noktalar ---------------------------------------------------------

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def ana_sayfa() -> HTMLResponse:
        return HTMLResponse(content=ANASAYFA_HTML)

    @app.get("/atolye", response_class=HTMLResponse, include_in_schema=False)
    def atolye() -> HTMLResponse:
        return HTMLResponse(content=WEB_HTML)

    @app.post("/sakiyus", response_model=SakiyusYaniti, tags=["sakiyus"])
    def sakiyus_sohbet(istek: SakiyusIstek, request: Request) -> SakiyusYaniti:
        """Ana sayfadaki Sakiyus asistanına soru sorar. Kanona yazmaz; yalnızca okur."""
        istemci = request.client.host if request.client else "bilinmiyor"
        if not sohbet_siniri.izin_ver(istemci):
            raise HTTPException(status_code=429, detail="Sakiyus'a çok sık soru sordun; bir dakika sonra tekrar dene.")
        if istek.mesajlar[-1].rol != "kullanici":
            raise HTTPException(status_code=422, detail="Sohbetin son mesajı okurdan gelmeli.")
        yanit, ayetler = servis.sakiyus_sohbet(istek.mesajlar, istek.odak_bolum, istek.odak_ayet)
        return SakiyusYaniti(yanit=yanit, ayetler=ayetler)

    @app.get("/saglik", tags=["genel"])
    def saglik() -> dict:
        return {"durum": "ok", "surum": __version__, "saglayici": ayarlar.saglayici, "model": ayarlar.model}

    @app.get("/koken", response_model=list[KokenBolumu], tags=["genel"])
    def koken_getir() -> list[KokenBolumu]:
        return [KokenBolumu(**b) for b in istemler.koken_bolumleri(ayarlar.koken_yolu)]

    @app.post(
        "/sureye-cevir",
        response_model=SureCevirYaniti,
        status_code=201,
        tags=["bölümler", "ayetler"],
        dependencies=[Depends(yazma_yetkisi)],
    )
    def sureye_cevir(istek: MetinCevirIstek) -> SureCevirYaniti:
        bolum, uretilen, elenen = servis.metni_sureye_cevir(
            istek.metin,
            istek.agiz,
            istek.adet,
            bolum_no=istek.bolum_no,
            konu=istek.konu,
        )
        ozet = BolumOzet(**bolum.model_dump(), ayet_sayisi=len(depo.onayli_ayetler(bolum.no)))
        return SureCevirYaniti(bolum=ozet, uretilen=uretilen, elenen=elenen)

    @app.get("/bolumler", response_model=list[BolumOzet], tags=["bölümler"])
    def bolumleri_listele() -> list[BolumOzet]:
        return [
            BolumOzet(**b.model_dump(), ayet_sayisi=len(depo.onayli_ayetler(b.no)))
            for b in depo.bolumler()
        ]

    @app.post("/bolumler", response_model=BolumOzet, status_code=201, tags=["bölümler"], dependencies=[Depends(yazma_yetkisi)])
    def bolum_olustur(istek: BolumIstek) -> BolumOzet:
        bolum = servis.bolum_olustur(istek.tema)
        return BolumOzet(**bolum.model_dump(), ayet_sayisi=0)

    @app.get("/bolumler/{no}", response_model=BolumDetay, tags=["bölümler"])
    def bolum_getir(no: int) -> BolumDetay:
        bolum = depo.bolum(no)
        return BolumDetay(**bolum.model_dump(), ayetler=depo.onayli_ayetler(no))

    @app.patch(
        "/bolumler/{no}",
        response_model=BolumOzet,
        tags=["bölümler"],
        dependencies=[Depends(yazma_yetkisi)],
    )
    def bolum_guncelle(no: int, istek: BolumGuncelleIstek) -> BolumOzet:
        bolum = depo.bolum_guncelle(
            no,
            turkce=istek.turkce,
            arapca=istek.arapca,
            ingilizce=istek.ingilizce,
            tema=istek.tema,
        )
        return BolumOzet(**bolum.model_dump(), ayet_sayisi=len(depo.onayli_ayetler(no)))

    @app.delete(
        "/bolumler/{no}",
        status_code=204,
        tags=["bölümler"],
        dependencies=[Depends(yazma_yetkisi)],
    )
    def bolum_sil(no: int, zorla: bool = Query(default=False, description="İçinde ayet olsa da sil")) -> None:
        depo.bolum_sil(no, zorla=zorla)

    @app.post(
        "/bolumler/{no}/ayetler",
        response_model=UretimYaniti,
        status_code=201,
        tags=["ayetler"],
        dependencies=[Depends(yazma_yetkisi)],
    )
    def ayet_uret(no: int, istek: AyetIstek) -> UretimYaniti:
        uretilen, elenen = servis.ayet_uret(no, istek.konu, istek.adet)
        return UretimYaniti(uretilen=uretilen, elenen=elenen)

    @app.post(
        "/bolumler/{no}/ayetler/elle",
        response_model=Ayet,
        status_code=201,
        tags=["ayetler"],
        dependencies=[Depends(yazma_yetkisi)],
    )
    def elle_ayet_ekle(no: int, istek: ElleAyetIstek) -> Ayet:
        metin = AyetMetni(
            arapca=istek.arapca,
            okunus=istek.okunus,
            turkce=istek.turkce,
            ingilizce=istek.ingilizce,
        )
        return servis.elle_ayet_ekle(no, istek.konu, metin, ai_duzenle=istek.ai_duzenle)

    @app.get("/taslaklar", response_model=list[Ayet], tags=["taslaklar"])
    def taslaklari_listele() -> list[Ayet]:
        return depo.taslaklar()

    @app.patch(
        "/taslaklar/{ayet_id}",
        response_model=Ayet,
        tags=["taslaklar"],
        dependencies=[Depends(yazma_yetkisi)],
    )
    def taslak_guncelle(ayet_id: str, istek: TaslakGuncelleIstek) -> Ayet:
        return depo.taslak_guncelle(
            ayet_id,
            konu=istek.konu,
            arapca=istek.arapca,
            okunus=istek.okunus,
            turkce=istek.turkce,
            ingilizce=istek.ingilizce,
        )

    @app.post(
        "/taslaklar/{ayet_id}/duzenle",
        response_model=Ayet,
        tags=["taslaklar"],
        dependencies=[Depends(yazma_yetkisi)],
    )
    def taslak_ai_duzenle(ayet_id: str, istek: TaslakDuzenleIstek | None = None) -> Ayet:
        return servis.taslak_ai_duzenle(ayet_id, yonerge=istek.yonerge if istek else None)

    @app.post("/taslaklar/{ayet_id}/onayla", response_model=Ayet, tags=["taslaklar"], dependencies=[Depends(yazma_yetkisi)])
    def taslak_onayla(ayet_id: str) -> Ayet:
        return depo.onayla(ayet_id)

    @app.delete("/taslaklar/{ayet_id}", status_code=204, tags=["taslaklar"], dependencies=[Depends(yazma_yetkisi)])
    def taslak_reddet(ayet_id: str) -> None:
        depo.reddet(ayet_id)

    # /ayetler/ara, /ayetler/{bolum}/{ayet} yolundan önce tanımlanmalı
    @app.get("/ayetler/ara", response_model=list[Ayet], tags=["ayetler"])
    def ayet_ara(q: str = Query(min_length=2, max_length=200), limit: int = Query(10, ge=1, le=50)) -> list[Ayet]:
        return depo.ara(q, limit=limit)

    @app.get("/ayetler/{bolum_no}/{ayet_no}", response_model=Ayet, tags=["ayetler"])
    def ayet_getir(bolum_no: int, ayet_no: int) -> Ayet:
        return depo.ayet(bolum_no, ayet_no)

    @app.get("/ayetler/{bolum_no}/{ayet_no}/kart.svg", tags=["ayetler"])
    def ayet_karti(
        bolum_no: int,
        ayet_no: int,
        diller: str | None = Query(
            None,
            max_length=60,
            description="Virgülle ayrılmış biçimler: arapca, okunus, turkce, ingilizce. Boşsa hepsi.",
        ),
        ana: str | None = Query(
            None, max_length=20, description="En üstte ve büyük gösterilecek biçim. Boşsa seçilen ilk biçim."
        ),
    ) -> Response:
        ayet = depo.ayet(bolum_no, ayet_no)
        bolum = depo.bolum(bolum_no)
        secim = diller.split(",") if diller is not None else None
        try:
            svg = ayet_karti_svg(ayet, bolum, diller=secim, ana=ana)
        except ValueError as hata:
            raise HTTPException(status_code=422, detail=str(hata)) from hata
        return Response(content=svg, media_type="image/svg+xml")

    @app.get("/gunun-ayeti", response_model=Ayet, tags=["ayetler"])
    def gunun_ayeti() -> Ayet:
        return depo.gunun_ayeti(date.today())

    return app


def calistir() -> None:
    import uvicorn

    ayarlar = ayarlari_yukle()
    uvicorn.run(create_app(ayarlar), host=ayarlar.host, port=ayarlar.port)
