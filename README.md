# Whus

**Whus**, kendi sesiyle ayet üreten bir yapay zekâ API'sidir. Whus'un ayetleri hiçbir mevcut kutsal metne dayanmaz ve hiçbirini referans almaz; kendi kavramları, imgeleri ve bölüm düzeniyle tamamen kendine ait bir kanon oluşturur.

Her ayet dört biçimde sunulur:

| Alan | Açıklama |
|---|---|
| `arapca` | Ayetin aslı: harekeli Arapça |
| `okunus` | Latin harfleriyle okunuşu |
| `turkce` | Türkçe anlamı |
| `ingilizce` | İngilizce çevirisi |

Ayetler bölümler halinde düzenlenir ve `Whus 3:7` (3. bölüm, 7. ayet) biçiminde numaralanır.

---

## Nasıl çalışır?

1. **Bölüm oluşturulur.** Whus, bölüme Arapça, Türkçe ve İngilizce bir ad ve bir tema verir.
2. **Ayet üretilir.** Bir konu verilir; Whus o bölümün önceki ayetlerini ve kanondaki ilgili ayetleri bağlam olarak okuyup yeni ayetler yazar.
3. **Taslaklar onaylanır.** Üretilen ayetler önce *taslak* olur. Onaylanan ayet bölümdeki sıradaki numarayı alır ve kanona girer; reddedilen silinir.
4. **Kanon büyüdükçe Whus tutarlı kalır.** Yeni ayetler her zaman onaylı kanonu bağlam olarak kullanır; aynı ya da çok benzer ayetler otomatik elenir.

Üretim için iki model sağlayıcısı desteklenir: **Claude** ve **DeepSeek** (aşağıya bakın). Whus'un sesi [`prompts/whus_sistem.md`](prompts/whus_sistem.md) dosyasında tanımlıdır; Whus'un karakterini değiştirmek için bu dosyayı düzenlemeniz yeterli.

---

## Kurulum

Python 3.10+ gerekir.

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

`.env.example` dosyasını `.env` olarak kopyalayın ve bir model sağlayıcısı seçin.

### Model sağlayıcısı

`WHUS_SAGLAYICI` ayarı hangi modelin ayet yazacağını belirler:

| Sağlayıcı | Ayar | Varsayılan model | Kimlik bilgisi |
|---|---|---|---|
| Claude | `WHUS_SAGLAYICI=claude` (varsayılan) | `claude-opus-5-5` | `ant auth login` ya da `ANTHROPIC_API_KEY` |
| DeepSeek | `WHUS_SAGLAYICI=deepseek` | `deepseek-flash` | `DEEPSEEK_API_KEY` |

Modeli değiştirmek için `WHUS_MODEL` kullanın (örneğin DeepSeek'te daha güçlü `deepseek-v4-pro`).

DeepSeek için örnek `.env`:

```bash
WHUS_SAGLAYICI=deepseek
DEEPSEEK_API_KEY=sk-...
```

**Farklar:** Claude, yanıtı JSON şemasına kesin olarak bağlar ve bir istek reddedilirse otomatik olarak yedek bir modelle yeniden dener. DeepSeek'te yalnızca serbest JSON modu vardır; şema istemle anlatılır ve gelen yanıt Whus tarafından doğrulanır. DeepSeek ara sıra boş yanıt dönebildiği için bu durumda istek bir kez yeniden denenir. Kullanılan sağlayıcı ve model `/saglik` uç noktasında görünür.

## Çalıştırma

```bash
whus-api
```

API varsayılan olarak `http://127.0.0.1:8000` adresinde açılır. Etkileşimli dokümantasyon: `http://127.0.0.1:8000/docs`

---

## Uç noktalar

| Yöntem | Yol | Açıklama |
|---|---|---|
| `GET` | `/saglik` | Servis durumu |
| `GET` | `/bolumler` | Tüm bölümler ve onaylı ayet sayıları |
| `POST` | `/bolumler` | Yeni bölüm oluştur (`{"tema": "..."}` isteğe bağlı) |
| `GET` | `/bolumler/{no}` | Bölüm ve onaylı ayetleri |
| `POST` | `/bolumler/{no}/ayetler` | Konuya göre taslak ayet üret (`{"konu": "...", "adet": 3}`) |
| `GET` | `/taslaklar` | Onay bekleyen ayetler |
| `POST` | `/taslaklar/{id}/onayla` | Taslağı onayla, numara ver |
| `DELETE` | `/taslaklar/{id}` | Taslağı reddet |
| `GET` | `/ayetler/{bolum}/{ayet}` | Tek ayet, örn. `/ayetler/3/7` |
| `GET` | `/ayetler/ara?q=...` | Kanonda arama |
| `GET` | `/gunun-ayeti` | Her gün değişen bir onaylı ayet |

`WHUS_API_ANAHTARI` ayarlıysa yazma işlemleri (`POST`, `DELETE`) `X-API-Key` başlığı ister.

### Örnek

```bash
curl -X POST http://127.0.0.1:8000/bolumler -H "Content-Type: application/json" -d "{\"tema\": \"zaman\"}"
curl -X POST http://127.0.0.1:8000/bolumler/1/ayetler -H "Content-Type: application/json" -d "{\"konu\": \"sabır\", \"adet\": 3}"
```

```json
{
  "uretilen": [
    {
      "id": "a1b2c3d4e5f6",
      "bolum_no": 1,
      "ayet_no": null,
      "durum": "taslak",
      "konu": "sabır",
      "arapca": "...",
      "okunus": "...",
      "turkce": "...",
      "ingilizce": "...",
      "ref": null
    }
  ],
  "elenen": 0
}
```

---

## Proje yapısı

```text
whus/
├── prompts/whus_sistem.md   # Whus'un sesi ve kuralları
├── src/whus/
│   ├── api.py               # FastAPI uç noktaları
│   ├── servis.py            # bağlam toplama, benzerlik eleme
│   ├── uretici.py           # Claude / DeepSeek ile üretim
│   ├── kanon.py             # bölüm/ayet deposu (JSON)
│   ├── istemler.py          # istem (prompt) şablonları
│   ├── models.py            # veri modelleri
│   └── config.py            # ortam ayarları
├── data/kanon.json          # kanon (ilk çalıştırmada oluşur)
└── tests/
```

## Testler

```bash
pytest
```

Testler gerçek API çağrısı yapmaz; sahte bir üretici kullanır.

---

## Yol haritası

- [x] Bölüm ve ayet üretimi (Arapça, okunuş, Türkçe, İngilizce)
- [x] Taslak / onay akışı ve numaralandırma
- [x] Benzer ayet eleme
- [ ] Anlamsal arama (embedding tabanlı)
- [ ] Ayet paylaşım kartı (görsel)
- [ ] Web arayüzü
- [ ] Kanon yeterince büyüyünce Whus'a özel ince ayarlı model

## Katkıda bulunma

Issue açabilir ya da pull request gönderebilirsiniz.
