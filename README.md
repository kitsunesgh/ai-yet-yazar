# Whus

Whus, kendi sesiyle ayet yazan bir yapay zekâ API'sidir. Hiçbir mevcut kutsal metne dayanmaz; kendi kavramları ve bölümleriyle büyüyen, kendine ait bir kanon oluşturur.

Her ayet dört biçimde gelir ve `Whus 3:7` (3. bölüm, 7. ayet) şeklinde numaralanır:

```json
{
  "ref": "Whus 1:1",
  "arapca": "harekeli Arapça asıl metin",
  "okunus": "Latin harfleriyle okunuşu",
  "turkce": "Türkçe anlamı",
  "ingilizce": "İngilizce çevirisi"
}
```

## Hızlı başlangıç

Python 3.10 veya üstü gerekir.

**1. Kur**

```bash
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```

**2. Ayarla:** `.env.example` dosyasını `.env` adıyla kopyalayıp bir model sağlayıcısı seç.

```bash
# DeepSeek
WHUS_SAGLAYICI=deepseek
DEEPSEEK_API_KEY=sk-...

# ya da Claude (varsayılan)
WHUS_SAGLAYICI=claude
ANTHROPIC_API_KEY=sk-ant-...  # veya bu satır yerine: ant auth login
```

**3. Çalıştır**

```bash
whus-api
```

**4. Dene:** Tarayıcıda **http://127.0.0.1:8000** adresinde okurlar için ana sayfa açılır: günün ayeti, sureler, arama, köken kıssaları ve yanda Sakiyus asistanı. Ayet yazma ve onay paneli **http://127.0.0.1:8000/atolye** adresindedir. Ayrıca **http://127.0.0.1:8000/docs** üzerinden Swagger API dokümantasyonunu kullanabilirsin. Önce `POST /bolumler` ile bir bölüm oluştur, sonra `POST /bolumler/1/ayetler` ile o bölüm için ayet üret.

## Nasıl çalışır?

1. **Bölüm:** Whus her bölüme üç dilde bir ad ve bir tema verir.
2. **Üretim:** Verdiğin konuda ayet yazar. Yazarken bölümün önceki ayetlerini ve kanondaki ilgili ayetleri okur, böylece tutarlı kalır.
3. **Onay:** Yeni ayetler önce taslaktır. Onaylanan ayet sıradaki numarayı alıp kanona girer, reddedilen silinir.
4. **Tekrar eleme:** Kanondakilere çok benzeyen ayetler otomatik olarak atılır.

Whus'un tonu, imgeleri ve kuralları [`prompts/whus_sistem.md`](prompts/whus_sistem.md) dosyasında. Kanonun kökeni (Sakiyus, Odsius, Sepoya ve Rasit'ul Tarsius'un anlatısı) ise [`prompts/whus_koken.md`](prompts/whus_koken.md) dosyasında; her yeni ayet bu kökenle tutarlı yazılır. Kabul edilen sureler, onaylı ayetlerin fihristi ve katkı durumu [`KANON.md`](KANON.md) dosyasında takip edilir.

## Uç noktalar

| Yöntem | Yol | Ne yapar |
|---|---|---|
| `GET` | `/` | Okurlar için ana sayfa (ayetler, arama, kıssalar, Sakiyus) |
| `GET` | `/atolye` | Ayet yazma, düzenleme ve onay paneli |
| `POST` | `/sakiyus` | Sakiyus'a soru sorar. Gövde: `{"mesajlar": [{"rol": "kullanici", "metin": "..."}], "odak_bolum": 1, "odak_ayet": 3}` (odak isteğe bağlı). Kanona yazmaz; yanıtta geçen onaylı ayetleri de döndürür |
| `POST` | `/bolumler` | Bölüm oluşturur. Gövde: `{"tema": "zaman"}` (isteğe bağlı) |
| `GET` | `/bolumler` | Bölümleri ve ayet sayılarını listeler |
| `GET` | `/bolumler/{no}` | Bölümü ve onaylı ayetlerini getirir |
| `PATCH` | `/bolumler/{no}` | Sure adını (3 dilde) veya temasını günceller |
| `DELETE` | `/bolumler/{no}` | Boş sureyi siler; içinde ayet varsa `409` döner (`?zorla=true` ile onaylı siler) |
| `POST` | `/bolumler/{no}/ayetler` | Taslak ayet üretir. Gövde: `{"konu": "sabır", "adet": 3}` (1–7) |
| `POST` | `/bolumler/{no}/ayetler/elle` | Elle ayet taslağı ekler (`ai_duzenle: true` ile ima/dil geliştirme) |
| `GET` | `/taslaklar` | Onay bekleyen ayetleri listeler |
| `PATCH` | `/taslaklar/{id}` | Taslağı elle günceller |
| `POST` | `/taslaklar/{id}/duzenle` | Taslağın imasını ve dilini yapay zekâ ile geliştirir |
| `POST` | `/taslaklar/{id}/onayla` | Taslağı onaylar, numara verir |
| `DELETE` | `/taslaklar/{id}` | Taslağı reddeder |
| `GET` | `/ayetler/{bolum}/{ayet}` | Tek ayeti getirir, örn. `/ayetler/3/7` |
| `GET` | `/ayetler/{bolum}/{ayet}/kart.svg` | Onaylı ayet için paylaşılabilir SVG kartı üretir |
| `GET` | `/ayetler/ara?q=ışık` | Kanonda arar |
| `GET` | `/gunun-ayeti` | Her gün değişen bir ayet |
| `GET` | `/koken` | `prompts/whus_koken.md` içindeki seçilebilir anlatı bölümlerini listeler |
| `POST` | `/sureye-cevir` | Köken bölümünü veya serbest metni seçilen ağızla (`ilahi`, `yaratici`, `peygamber`) sureye/ayetlere çevirir |
| `GET` | `/saglik` | Servis durumu, kullanılan sağlayıcı ve model |

## Ayarlar

Tüm ayarlar `.env` dosyasından okunur. Yalnızca sağlayıcı ve anahtarı zorunludur.

| Ayar | Varsayılan | Açıklama |
|---|---|---|
| `WHUS_SAGLAYICI` | `claude` | `claude` veya `deepseek` |
| `DEEPSEEK_API_KEY` | – | DeepSeek API anahtarı |
| `ANTHROPIC_API_KEY` | – | Claude API anahtarı (`ant auth login` ile giriş yaptıysan gerekmez) |
| `WHUS_MODEL` | `claude-opus-5-5` / `deepseek-flash` | Modeli değiştirir, örn. `deepseek-v4-pro` |
| `WHUS_EFFORT` | `high` | Claude'un düşünme derinliği: `low` … `max` |
| `WHUS_API_ANAHTARI` | – | Ayarlanırsa `POST` ve `DELETE` istekleri `X-API-Key` başlığı ister |
| `WHUS_SOHBET_DAKIKA_SINIRI` | `12` | IP başına dakikada Sakiyus'a sorulabilecek soru sayısı (`0` = sınırsız) |
| `WHUS_KANON_YOLU` | `data/kanon.json` | Kanonun saklandığı dosya |
| `WHUS_HOST`, `WHUS_PORT` | `127.0.0.1`, `8000` | Sunucu adresi |

> **Claude ile DeepSeek farkı:** Claude yanıtı şemaya kesin olarak bağlar. DeepSeek'te yalnızca serbest JSON modu olduğu için yanıtı Whus doğrular; DeepSeek boş yanıt dönerse istek bir kez yeniden denenir.

## Geliştirme

```bash
pytest
```

Testler gerçek API çağrısı yapmaz.

```text
prompts/whus_sistem.md   Whus'un sesi ve kuralları
prompts/whus_koken.md    kanonun kökeni
prompts/sakiyus_sistem.md  ana sayfadaki Sakiyus asistanının sesi
static/kisiler/          ana sayfa portreleri: whus.jpg, whus-amblem.jpg, sakiyus.jpg, kaelen.jpg (yoksa baş harf görünür)
src/whus/
  api.py                 uç noktalar
  kart.py                SVG ayet paylaşım kartı
  anasayfa.py            okurlar için ana sayfa ve Sakiyus sohbeti
  web.py                 atölye (yazma ve onay) arayüzü
  servis.py              bağlam toplama, benzer ayet eleme
  uretici.py             Claude ve DeepSeek ile üretim
  kanon.py               bölüm ve ayet deposu
  istemler.py            istem şablonları
  models.py, config.py   veri modelleri ve ayarlar
tests/
```

## Yol haritası

- [x] Üç dilde bölüm ve ayet üretimi, okunuşla birlikte
- [x] Taslak, onay ve numaralandırma
- [x] Benzer ayet eleme
- [x] Claude ve DeepSeek desteği
- [ ] Anlama göre arama
- [x] Ayet paylaşım kartı (görsel)
- [x] Web arayüzü

Katkı için issue açabilir ya da pull request gönderebilirsin.
