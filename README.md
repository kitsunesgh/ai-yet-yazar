# ai-yet-yazar

Kur'an-ı Kerim'deki ayetlerin üslup, dil, retorik ve yapısal özelliklerini referans alarak kullanıcının belirlediği konularda **yapay (kurgusal) ayet tarzında metinler** üreten deneysel bir yapay zekâ projesidir.

---

## Proje Hakkında

`ai-yet-yazar`, büyük dil modelleri (LLM) ve bilgi erişim yöntemleri kullanarak:

1. **Ayet Bilgisi ve Üslup Analizi:** Kur'an ayetlerinin metin yapısını, hitap biçimlerini, kavram örüntülerini, öğüt/kıssa kurgusunu ve bitiş (fezlike) kalıplarını inceler.
2. **Konu Tabanlı Üretim:** Kullanıcının verdiği herhangi bir konuda (örneğin *sabır, adalet, doğa, zaman, teknoloji* vb.) bu üslup ve yapıya uygun **yapma bir ayet metni** üretir.

> [!NOTE]
> Bu proje tamamen **deneysel ve yapay zekâ araştırma** amaçlı geliştirilmektedir. Üretilen çıktılar yapay zekâ tarafından oluşturulmuş kurgusal metinlerdir; gerçek ayetlerle karıştırılmamalı ve dini kaynak olarak kullanılmamalıdır.

---

## Planlanan Çalışma Mantığı

- **Veri ve Bilgi Tabanı (RAG):** Ayet metinleri ve mealleri indekslenerek, kullanıcının girdiği konuya en yakın kavram ve üslup örnekleri modele bağlam olarak verilir.
- **Prompt / İnce Ayar (Fine-Tuning):** Modelin yalnızca içerik değil, ayetlerin ritmik, veciz ve edebi üslubunu da koruyacak şekilde yönlendirilmesi sağlanır.
- **Çıktı Formatı:** Üretilen metnin hangi konuyu işlediği, üslup açısından hangi temalardan esinlendiği ve yapay üretim olduğu bilgisiyle birlikte sunulması hedeflenir.

---

## Hedeflenen Özellikler

- [ ] Konu veya anahtar kelime girerek yapay ayet üretme
- [ ] Türkçe (meal üslubu) ve/veya Arapça metin çıktısı desteği
- [ ] Üretimde referans alınan üslup/kavram benzerliklerini listeleme
- [ ] Basit CLI veya web arayüzü üzerinden kolay kullanım
- [ ] Otomatik "yapay zekâ üretimi" filigranı / bilgilendirmesi

---

## Önerilen Klasör Yapısı

```text
ai-yet-yazar/
├── data/          # Referans ayet verileri ve işlenmiş veri setleri
├── prompts/       # Üslup ve üretim için sistem prompt şablonları
├── src/           # RAG, model bağlantısı ve üretim kodları
├── .gitignore
└── README.md
```

---

## Katkıda Bulunma

Proje henüz başlangıç aşamasındadır. Fikir, veri seti düzenlemesi, prompt tasarımı veya kod katkısı için issue açabilir ya da pull request gönderebilirsiniz.
