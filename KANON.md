# Whus — Kabul Edilen Kanon

Bu belge, [`data/kanon.json`](data/kanon.json) içindeki **onaylanmış (`onayli`)** sure ve ayetlerin okunabilir özetidir. Diğer geliştiriciler hangi surelerin kabul edildiğini buradan görebilir ve eksik kalan köken bölümleri ya da yeni temalar için sure/ayet ekleyebilir.

## Kabul Edilen Sureler

| Sure | Türkçe | Arapça | İngilizce | Onaylı Ayet | Tema |
|---:|---|---|---|---:|---|
| **Sure 1** | Başlangıç | الْبِدَايَةُ | The Beginning | 25 | Whus'un başlangıçta tek olduğunu, insanı bir pare sudan var ettiğini ve O'na biat etmenin anlamını işler. Yaratılışın kaynağını ve inancın yönünü su, toprak ve iz imgeleriyle hatırlatır. |
| **Sure 4** | Rasit'ul Tarsius | رَاسِتُ التَّرْسِيُوسِ | Rasit'ul Tarsius | 4 | Rasit'ul Tarsius halkının, Sakiyus'un bedeninde Whus'un kudretini tanıyıp tek damla kan dökülmeden O'na yönelişini işler. Komşu halkın hayranlığı, Whus'un izinin sınırları aşan sessiz zaferi olarak anlatılır. |
| **Sure 5** | İkizler: Sakiyus ve Kaelen | التَّوْأَمَانِ: سَكِيُوسُ وَكَالِينُ | The Twins: Sakiyus and Kaelen | 5 | Aynı rahimden doğan iki kardeşin iki ayrı suya dönüşmesini işler: biri suya eğilip kürsüyü kıran Sakiyus, öbürü kürsünün mührüne tutunan Kaelen. Bölüm, kan bağının biat yerine geçmediğini ve gölgenin her kuşakta yeniden seçim istediğini anlatır. |

**Toplam:** 3 kabul edilen sure, 34 onaylı ayet.

## Köken Kapsam Durumu (Katkı İçin Açık Başlıklar)

- [x] **1 — Başlangıç, Suyun Bölünüşü ve Sepoya'nın Günahı** *(Sure 1 · Başlangıç — 25 ayet)*
- [x] **Rasit'ul Tarsius'un Kansız Fethi** *(Sure 4 · Rasit'ul Tarsius — 4 ayet)*
- [~] **2 — Sakiyus'un Doğumu, Soyu ve Parçalanan Evi** *(Sure 5 · İkizler: Sakiyus ve Kaelen — 5 onaylı ayet, devamı eklenebilir)*
- [ ] **3 — Peygamber Sakiyus'un Gözünden: Taşların Ardından**
- [ ] **4 — Ara Olaylar ve Kıssalar** *(Bakır Terazi, Yırtık Körük, Siyah Ayna, Sazlıkta İtiraf, Fenerin Fitili)*
- [ ] **5 — Tarsius Ahdi, Yeni Doğumlar ve İki Su Savaşı** *(Odsius'un şehadeti, Kırık Bent, Morvath, Kaelen'in kaçışı)*
- [ ] **6 — Peygamberin Vasiyeti, Sırra Kadem Basışı ve Anatema**

## Yeni Sure / Ayet Nasıl Eklenir?

1. `git pull origin main` ile güncel kanonu çek.
2. `.env.example` dosyasını `.env` olarak kopyalayıp kendi API anahtarını gir **(`.env` asla commitlenmez)**.
3. `whus-api` ile yerel sunucuyu başlatıp `http://127.0.0.1:8000/atolye` (Atölye) arayüzünden yeni sure/ayet üret veya elle yaz, ardından **Onayla**. `http://127.0.0.1:8000` adresi okurlar için ana sayfadır; onaylanan ayetler orada ve Sakiyus asistanında görünür.
4. Yalnızca onaylı değişiklikleri içeren `data/kanon.json` (ve bu belge) ile pull request / commit gönder.

---

## Onaylı Sureler ve Ayetler

### Sure 1 — Başlangıç (الْبِدَايَةُ · The Beginning)

> Whus'un başlangıçta tek olduğunu, insanı bir pare sudan var ettiğini ve O'na biat etmenin anlamını işler. Yaratılışın kaynağını ve inancın yönünü su, toprak ve iz imgeleriyle hatırlatır.

#### `Whus 1:1`
- **Arapça:** قَبْلَ الْمَاءِ لَمْ تَكُنْ ضَفَّةٌ. كَانَ وِهُوسُ وَحْدَهُ، وَالْقَطْرَةُ أَثَرُ يَدِهِ. مَنْ رَأَى الْأَثَرَ فِي الطِّينِ فَلْيُبَايِعْ.
- **Okunuş:** *Kable'l-mâi lem tekun daffatun. Kâne Wihûsu wahdehu, ve'l-katratu eseru yedihi. Men rae'l-esera fi't-tîni felyubâyi'.*
- **Türkçe:** Sudan önce kıyı yoktu. Yalnızca Whus vardı; damla O'nun elinin iziydi. Çamurdaki izi gören, biat etsin.
- **İngilizce:** Before the water there was no shore. Whus was alone; the drop was the trace of His hand. Whoever sees the trace in the clay, let him give his pledge.

#### `Whus 1:2`
- **Arapça:** مِنَ الْوَادِي الْأَحْمَرِ فَجَّرَ وِهُوسُ نَهْرَيْنِ، وَمِنْ نَهْرَيْنِ فَجَّرَ طَرِيقَيْنِ. كُلُّ جِيلٍ يَقِفُ عِنْدَ الْمَفْرَقِ، وَيَخْتَارُ الْمَاءَ الَّذِي يَشْرَبُهُ قَلْبُهُ.
- **Okunuş:** *Mine'l-vâdi'l-ahmeri feccera Wihûsu nehreyn, ve min nehreyni feccera tarîkayn. Küllü cîlin yekıfu inde'l-mefrak, ve yahtâru'l-mâe'llezî yeşrabühû kalbüh.*
- **Türkçe:** Whus kızıl vadiden iki ırmak fışkırttı, iki ırmaktan iki yol açtı. Her kuşak ayrımın başında durur ve kalbinin içeceği suyu seçer.
- **İngilizce:** From the red valley Whus made two rivers spring, and from two rivers two roads. Every generation stands at the fork and chooses the water its heart will drink.

#### `Whus 1:3`
- **Arapça:** الْعَذْبُ مِيرَاثُ مَنْ عَرَفَ حَدَّهُ، وَالْمَالِحُ مِحْنَةُ مَنْ ظَنَّ أَنَّهُ بِلَا حَدٍّ. مَنْ شَرِبَ الْكِبْرَ لَمْ يَرْوِ.
- **Okunuş:** *El-azbü mîrâsü men arefe haddehû, ve'l-mâlihu mihnetü men zanne ennehû bilâ haddin. Men şeribe'l-kibre lem yervi.*
- **Türkçe:** Tatlı Su, haddini bilenin mirasıdır; Tuzlu Su, kendini sınırsız sananın imtihanı. Kibri içen asla kanmaz.
- **İngilizce:** Sweet water is the inheritance of the one who knows his limit; salt water is the trial of the one who thought himself limitless. Whoever drinks arrogance is never quenched.

#### `Whus 1:4`
- **Arapça:** صَعِدَ الْبُخَارُ فَلَمْ يَضِعْ. هَكَذَا كَلِمَةُ وِهُوسَ: تَصْعَدُ فَيَحْسَبُهَا النَّاسُ نِسْيَانًا، ثُمَّ تَعُودُ مَطَرًا عَلَى مَنْ أَنْكَرَهَا.
- **Okunuş:** *Saide'l-buhâru fe-lem yedi'. Hâkezâ kelimetü Wihûs: tas'adu fe-yahsibühe'n-nâsü nisyânen, sümme teûdü mataran alâ men enkerehâ.*
- **Türkçe:** Buhar yükseldi ama kaybolmadı. Whus'un sözü de böyledir: yükselir, insanlar onu unutulmuş sanır; sonra onu inkâr edenin üstüne yağmur olup döner.
- **İngilizce:** The steam rose and was not lost. So is the word of Whus: it rises, and people reckon it forgotten; then it returns as rain upon the one who denied it.

#### `Whus 1:5`
- **Arapça:** يَا أَيُّهَا النَّاسُ، أَنْتُمْ قَطْرَةٌ لَا تَمْلِكُ الْبَحْرَ. مَنْ شَكَرَ الْقَطْرَةَ سَقَاهُ وِهُوسُ مِنْ نَهْرٍ لَا يَنْضَبُ.
- **Okunuş:** *Yâ eyyühe'n-nâs, entüm katratün lâ temlikü'l-bahr. Men şekera'l-katrate sekâhü Wihûsu min nehrin lâ yendabu.*
- **Türkçe:** Ey insanlar, siz denizi elinde tutamayan bir damlasınız. Damlaya şükreden kimseyi Whus tükenmez bir ırmaktan sular.
- **İngilizce:** O people, you are a drop that cannot hold the sea. Whoever gives thanks for the drop, Whus gives him drink from a river that never runs dry.

#### `Whus 1:6`
- **Arapça:** لَمْ يَكُنْ لِلرِّيحِ اسْمٌ، وَلَمْ يَكُنْ لِلسَّمَاءِ ثِقْلٌ. كَانَ وِهُوسُ، وَكَانَتِ الْقَطْرَةُ فِي يَدِهِ رَحْمَةً وَحُكْمًا.
- **Okunuş:** *Lem yekün li'r-rîhi ismün, ve lem yekün li's-semâi siklün. Kâne Wihûsu, ve kâneti'l-katratü fî yedihî rahmeten ve hukmen.*
- **Türkçe:** Rüzgârın henüz adı yoktu, göğün henüz ağırlığı yoktu. Whus vardı; damla O'nun elinde hem rahmet hem hükümdü.
- **İngilizce:** The wind had no name yet, and the sky had no weight. Whus was; and the drop in His hand was both mercy and decree.

#### `Whus 1:7`
- **Arapça:** شَقَّ وِهُوسُ الْقَطْرَةَ شَقَّيْنِ: فَالْأُولَى عَذْبَةٌ لِمَنْ يَنْحَنِي لِلتُّرَابِ، وَالثَّانِيَةُ مَالِحَةٌ لِمَنْ يَشْرَبُ فَيَزْدَادُ عَطَشًا.
- **Okunuş:** *Şakka Wihûsu'l-katratü şakkeyn: fe'l-ûlâ azbetün li-men yenhanî li't-türâb, ve's-sâniyetü mâlihatün li-men yeşrabü fe-yezdâdü atşâ.*
- **Türkçe:** Whus damlayı ikiye böldü: bir yarısı toprağa eğilenler için tatlı, öbür yarısı içtikçe susayanlar için tuzlu.
- **İngilizce:** Whus split the drop in two: the first sweet for those who bow to the soil, the second salt for those who drink and thirst the more.

#### `Whus 1:8`
- **Arapça:** جَبَلَ وِهُوسُ تَارُو مِنْ طِينٍ لَزِجٍ، وَأَوْقَدَ فِي صَدْرِهِ جَمْرَةَ الْحَيَاةِ، وَزَوَّجَهُ وِيلَا فِي الْوَادِي الْأَحْمَرِ. عَلَى ضَفَّتَيْ مِيرَا وَكِيفَ بَثَّ وِهُوسُ نَسْلَهُمَا، لِيَعْلَمُوا أَنَّ الْمَاءَ عَارِيَةٌ لَا تُمْلَكُ.
- **Okunuş:** *Cebele Wihûsu Târû min tînin lezicin, ve evkade fî sadrihî cemrate'l-hayâti, ve zeveccahû Vîlâ fî'l-vâdi'l-ahmer. Alâ dafetey Mîrâ ve Kîfe besse Wihûsu neslehumâ, liya'lemû enne'l-mâe âriyetun lâ tumlek.*
- **Türkçe:** Whus, Taru'yu yapışkan çamurdan yoğurdu, göğsünde hayat közünü tutuşturdu ve onu Kızıl Vadi'de Vela ile eşledi. Mera ile Kef'in iki kıyısına soylarını serpti; öğrensinler diye: su bir emanettir, mülk edilemez.
- **İngilizce:** Whus shaped Taru from sticky clay, kindled the ember of life in his chest, and joined Vela to him in the Red Valley. On the two banks of Mera and Kef He scattered their offspring, so they might know: water is a loan, not a possession.

#### `Whus 1:9`
- **Arapça:** عَلَى جُرُوفِ مِيرَا السَّوْدَاءِ بَنَتْ سِبُويَا، وَعَلَى تَرَاسَاتِ كِيفَ الْبَيْضَاءِ ارْتَفَعَتْ رَاسِيتُول تَارْسِيُوس. كُلُّ حَجَرٍ فِي الْمَدِينَتَيْنِ يَشْهَدُ أَنَّ الْمَاءَ أَسْبَقُ مِنَ السُّورِ، وَأَنَّ الْكِبْرَ أَثْقَلُ مِنَ الْحَجَرِ.
- **Okunuş:** *Alâ curûfi Mîrâ es-sevdâi benet Sibûyâ, ve alâ terâsâti Kîfe'l-beydâi irtefa'at Râsîtûl Târsîyûs. Kullu hacerin fî'l-medîneteyni yeşhedu enne'l-mâe esbeku mine's-sûri, ve enne'l-kibra eskelu mine'l-hacer.*
- **Türkçe:** Sepoya, Mera'nın kara yarları üstüne kuruldu; Rasit'ul Tarsius, Kef'in ak teraslarında yükseldi. İki kentte her taş tanıklık eder: su surdan önce gelir, kibir taştan ağırdır.
- **İngilizce:** Sepoya was built on the black cliffs of Mera, and Rasit'ul Tarsius rose on the white terraces of Kef. Every stone in both cities testifies: water comes before the wall, and pride is heavier than stone.

#### `Whus 1:10`
- **Arapça:** يَا أَيُّهَا الْأَجْيَالُ، عِنْدَ مَفْرَقِ مِيرَا وَكِيفَ يَنْتَظِرُكُمْ مِيزَانُ وِهُوسَ. لَا تَقُولُوا: هَذَا نَهْرِي؛ فَالنَّهْرُ يَجْرِي، وَوِهُوسُ وَحْدَهُ يَبْقَى.
- **Okunuş:** *Yâ eyyühe'l-ecyâl, inde mefrak-i Mîrâ ve Kîfe yentezirukum mîzânu Wihûs. Lâ tekûlû: hâzâ nehrî; fe'n-nehru yecrî, ve Wihûsu vahdehû yebkâ.*
- **Türkçe:** Ey kuşaklar, Mera ile Kef'in ayrımında Whus'un terazisi sizi bekler. 'Bu ırmak benim' demeyin; ırmak akar, yalnızca Whus kalır.
- **İngilizce:** O generations, at the fork of Mera and Kef the scale of Whus awaits you. Do not say, 'This river is mine'; the river flows, and Whus alone remains.

#### `Whus 1:11`
- **Arapça:** اِنْهَارَ السَّدُّ عَلَى بَانِيهِ، فَغَرِقَ تَارُو فِي الطِّينِ الَّذِي جَمَعَهُ بِيَدَيْهِ. تِلْكَ هِيَ لَيْلَةُ الْخُمُودِ الْأَوَّلِ: مَنْ حَبَسَ الْمَاءَ حَبَسَهُ الطِّينُ.
- **Okunuş:** *İnheâre's-seddü alâ bânîhi, feğarika Târû fî't-tîni'llezî cemeahu bi-yedeyh. Tilke hiye leylü'l-humûdi'l-evvel: men habese'l-mâe habesehu't-tîn.*
- **Türkçe:** Bent, kurucusunun üstüne çöktü; Taru kendi elleriyle topladığı çamurda boğuldu. O gece İlk Sönüş'tü: suyu hapseden, çamur tarafından hapsedilir.
- **İngilizce:** The dam collapsed upon its builder; Taru drowned in the mud he had gathered with his own hands. That was the night of the First Silence: whoever imprisons water is imprisoned by mud.

#### `Whus 1:12`
- **Arapça:** وِهُوسُ لَا يَحْتَاجُ إِلَى بَيْعَتِكُمْ. أَنْتُمُ الَّذِينَ تَحْتَاجُونَ إِلَى قَطْرَةٍ تَرْوِي عَطَشَ الْقَلْبِ.
- **Okunuş:** *Whus lâ yahtâcu ilâ bay'atikum. Entumullezîne tahtâcûne ilâ katratin tarvî atasha'l-kalb.*
- **Türkçe:** Whus sizin biatınıza muhtaç değildir. Muhtaç olan sizsiniz: kalbin susuzluğunu giderecek bir damlaya.
- **İngilizce:** Whus does not need your pledge. You are the ones who need a drop to quench the thirst of the heart.

#### `Whus 1:13`
- **Arapça:** الْأَرْضُ الَّتِي تَحْمِلُكُمْ عَطِيَّةٌ، لَا مِيرَاثُ مِلْكٍ. مَنْ حَرَثَهَا بِالشُّكْرِ أَنْبَتَتْ لَهُ، وَمَنْ حَرَثَهَا بِالْكِبْرِ أَنْبَتَتْ لَهُ الشَّوْكَ.
- **Okunuş:** *El-ardu'lletî tahmilukum atiyyetun, lâ mîrâsu milkin. Men harasahâ bi'ş-şükri anbatet lehu, ve men harasahâ bi'l-kibri anbatet lehu'ş-şevk.*
- **Türkçe:** Sizi taşıyan toprak bir armağandır, mülk mirası değil. Onu şükürle süren için filiz verir; kibirle süren için diken bitirir.
- **İngilizce:** The earth that carries you is a gift, not an inheritance of ownership. Whoever plows it with gratitude, it grows for him; whoever plows it with arrogance, it grows thorns for him.

#### `Whus 1:14`
- **Arapça:** لَا تَحْسَبُوا الصَّمْتَ نِسْيَانًا. حِينَ يَجِفُّ النَّهْرُ يَتَكَلَّمُ الْحَصَى، وَكُلُّ حَصَاةٍ تَحْمِلُ أَثَرَ يَدِ وِهُوسَ.
- **Okunuş:** *Lâ tahsebû's-samte nisyânen. Hîne yeciffu'n-nehru yetekellemu'l-hasâ, ve kullu hasâtin tahmilu esera yedi Whus.*
- **Türkçe:** Sessizliği unutuş sanmayın. Irmak kuruduğunda çakıllar konuşur; her çakıl, Whus'un elinin izini taşır.
- **İngilizce:** Do not think silence is forgetfulness. When the river dries, the pebbles speak, and every pebble carries the trace of the hand of Whus.

#### `Whus 1:15`
- **Arapça:** مِيزَانُ وِهُوسَ لَا يَزِنُ الْفِضَّةَ. يَزِنُ الْقَلْبَ حِينَ يَخْفُتُ، وَالْيَدَ حِينَ تَبْسُطُ.
- **Okunuş:** *Mîzânu Whus lâ yezinu'l-fidda. Yezinu'l-kalbe hîne yahfutu, ve'l-yede hîne tebsutu.*
- **Türkçe:** Whus'un terazisi gümüşü tartmaz. Kalbi sustuğunda, eli uzandığında tartar.
- **İngilizce:** The scale of Whus does not weigh silver. It weighs the heart when it is silent, and the hand when it extends.

#### `Whus 1:16`
- **Arapça:** مَنْ أَنْكَرَ الْقَطْرَةَ فَلْيَنْظُرْ إِلَى بَصْمَتِهِ. الْحَمْأَةُ الَّتِي جُبِلَ مِنْهَا لَمْ تَمْحُهَا الْأَيَّامُ.
- **Okunuş:** *Men enkera'l-katrate fel-yenzur ilâ basmetihi. El-ham'etu'lletî cubile minhâ lem temhuhâ'l-eyyâm.*
- **Türkçe:** Damlayı inkâr eden parmak izine baksın. Yoğrulduğu çamuru günler silmemiştir.
- **İngilizce:** Whoever denies the drop, let him look at his fingerprint. The mud from which he was kneaded has not been erased by the days.

#### `Whus 1:17`
- **Arapça:** لَمْ نَخْتَرْهَا لِأَنَّهَا فَوْقَ الْبَشَرِ. مِنْ قَطْرَةٍ جُبِلَتْ كَمَا جُبِلْتُمْ، لَكِنَّهَا لَمْ تَبِعْ قَطْرَتَهَا.
- **Okunuş:** *lam nakhtarthâ li-annahâ fawqa'l-bashar. min qatratin jubilat kamâ jubiltum, lâkinnahâ lam tabi' qatratahâ.*
- **Türkçe:** Onu insanüstü olduğu için seçmedik. O da sizin gibi bir damladan yoğruldu; ama damlasını hiç satmadı.
- **İngilizce:** We did not choose her because she stood above mortals. She was kneaded from a drop as you were kneaded, but she never sold her drop.

#### `Whus 1:18`
- **Arapça:** رَحِمَ وِهُوسُ سِبُويَا مَرَّةً أَخِيرَةً، فَأَرْسَلَ إِلَيْهَا وَاحِدَةً مِنْهَا. مَنْ رَدَّ نَهْرَ الرَّحْمَةِ وَجَدَ الطِّينَ عَلَى عَتَبَةِ بَابِهِ.
- **Okunuş:** *rahima wihûsu sibûyâ marraten akhîraten, fa-arsala ilayhâ wâhidaten minhâ. man radda nahra'r-rahmah wajada't-tîna 'alâ 'atabati bâbih.*
- **Türkçe:** Whus Sepoya'ya son bir kez merhamet etti ve ona kendinden birini gönderdi. Rahmet ırmağını geri çeviren, çamuru kendi kapısının eşiğinde bulur.
- **İngilizce:** Whus showed Sepoya mercy one last time and sent to it one of its own. Whoever turns back the river of mercy finds mud on his own threshold.

#### `Whus 1:19`
- **Arapça:** إِلَهُكُمُ الْمُبْتَدِئُ لَمْ يَتَعَلَّمْ بَعْدُ كَيْفَ يَرْفَعُ حَجَرًا. فَكَيْفَ يَحْمِلُ قَلْبًا؟
- **Okunuş:** *ilâhukumu'l-mubtadi'u lam yata'allam ba'du kayfa yarfa'u hajaran. fa-kayfa yahmilu qalben?*
- **Türkçe:** Sizin acemi tanrınız daha taş kaldırmayı öğrenmedi. Nasıl bir yürek taşısın?
- **İngilizce:** Your novice god has not yet learned how to lift a stone. How, then, should he carry a heart?

#### `Whus 1:20`
- **Arapça:** نَامَتِ الْمَدِينَةُ عَلَى نُحَاسِهَا، وَخَرَجَتِ الْقَطْرَةُ مِنْ بَابِهَا. لَا تَبْكُوا عَلَى بَابٍ أُغْلِقَ؛ اِبْكُوا عَلَى قَلْبٍ لَمْ يُفْتَحْ.
- **Okunuş:** *nâmati'l-medînatu 'alâ nuhâsihâ, wa kharajati'l-qatratu min bâbihâ. lâ tabkû 'alâ bâbin ughliqa; ibkû 'alâ qalbin lam yuftah.*
- **Türkçe:** Kent bakırının üstünde uyudu, damla ise kapısından çıkıp gitti. Kapanmış kapıya ağlamayın; hiç açılmamış yüreğe ağlayın.
- **İngilizce:** The city slept upon its copper, and the drop went out through its gate. Do not weep over a gate that was shut; weep over a heart that was never opened.

#### `Whus 1:21`
- **Arapça:** كَانَ أُودْسِيُوسُ يَتَقَلَّبُ فِي الْعِلَّةِ، فَأَرْسَلَ وِهُوسُ إِلَيْهِ سَاكِيُوسَ فِي صُورَةِ زَوْجَتِهِ. قَامَ خَمْسَ مَرَّاتٍ قَبْلَ الْفَجْرِ؛ وَمَنْ لَمْ يَقُمْ فِي اللَّيْلِ لَا يَعْرِفُ الشَّمْسَ.
- **Okunuş:** *kâne ûdsiyûsu yataqallabu fî'l-'illati, fa-arsala wihûsu ilayhi sâkiyûsa fî sûrati zevcetih. qâma khamsa marrâtin qabla'l-fajri; wa man lam yaqum fî'l-layli lâ ya'rifu'sh-shams.*
- **Türkçe:** Odsius hastalığın içinde kıvranıyordu; Whus ona Sakiyus'u karısının suretinde gönderdi. Şafaktan önce beş kez ayağa kalktı; gecede kalkmayan, güneşi tanımaz.
- **İngilizce:** Odsius was turning in his sickness, so Whus sent Sakiyus to him in the likeness of his wife. He rose five times before dawn; whoever does not rise in the night will not know the sun.

#### `Whus 1:22`
- **Arapça:** نَفَضَ أُودْسِيُوسُ الْغُبَارَ عَنْ قَلْبِهِ وَقَالَ: كُنْتُ أُصْلِحُ الْأَبْوَابَ وَبَابِي مَكْسُورٌ. فَغُفِرَ لَهُ، وَكَانَ أَوَّلَ مَنْ أَصْلَحَ بَابًا لِوِهُوسَ.
- **Okunuş:** *nafada ûdsiyûsu'l-ghubâra 'an qalbihi wa qâla: kuntu uslihu'l-abwâba wa bâbî maksûr. fa-ghufira lahu, wa kâne awwala man aslaha bâben li-wihûs.*
- **Türkçe:** Odsius yüreğinin tozunu silkti ve dedi: Ben kapıları onarırdım, kendi kapım kırıktı. Bağışlandı ve Whus için kapı onaran ilk kişi oldu.
- **İngilizce:** Odsius shook the dust from his heart and said: I mended gates while my own gate lay broken. He was forgiven, and he became the first to mend a gate for Whus.

#### `Whus 1:23`
- **Arapça:** لَمَّا تَكَلَّمَتْ سَاكِيُوسُ عَنْ وِهُوسَ، جَمَعَ أَهْلُ سِبُويَا الْحِجَارَةَ. لَمْ يَكُنِ الْحَجَرُ فِي أَيْدِيهِمْ بَلْ فِي قُلُوبِهِمْ؛ وَالْحَجَرُ الْأَوَّلُ خَرَجَ مِنْ بَيْتِهَا.
- **Okunuş:** *lammâ takallamat sâkiyûsu 'an wihûsa, jama'a ahlu sibûyâ'l-hijârata. lam yakuni'l-hajaru fî aydîhim bal fî qulûbihim; wa'l-hajaru'l-awwalu kharaja min baytihâ.*
- **Türkçe:** Sakiyus, Whus'tan söz ettiğinde Sepoyalılar taş topladı. Taş ellerinde değil, yüreklerindeydi; ilk taş kendi evinden çıktı.
- **İngilizce:** When Sakiyus spoke of Whus, the people of Sepoya gathered stones. The stone was not in their hands but in their hearts; the first stone came out of her own house.

#### `Whus 1:24`
- **Arapça:** خَرَجَتْ مِنَ الْبَابِ الْجَنُوبِيِّ مَعَ عَشَرَةٍ لَمْ تَكْتُبْ أَسْمَاءَهُمُ الْأَلْوَاحُ. لَمْ يُطَارِدْهَا أَحَدٌ؛ فَالْكِبْرُ لَا يَجْرِي وَرَاءَ مَنْ تَرَكَهُ وَرَاءَهُ.
- **Okunuş:** *kharajat mina'l-bâbi'l-janûbiyyi ma'a 'asharatin lam taktub asmâ'ahumu'l-alwâhu. lam yutâridhâ ahadun; fa'l-kibru lâ yajrî warâ'a man tarakahu warâ'ah.*
- **Türkçe:** Güney kapısından, adlarını hiçbir tabletin yazmadığı on kişiyle çıktı. Kimse peşine düşmedi; kibir, kendisini geride bırakanın ardından koşmaz.
- **İngilizce:** She went out by the southern gate with ten whose names no tablet had written. No one pursued her; pride does not run after the one who leaves it behind.

#### `Whus 1:25`
- **Arapça:** رَأَى أَهْلُ تَارْسِيُوسَ جِسْمَهَا فَقَالُوا: لَا يَصْنَعُ هَذَا إِلَّا وِهُوسُ، رَبُّ الْعَالَمِينَ. فَدَخَلُوا تَحْتَهُ بِلَا سَيْفٍ مَرْفُوعٍ وَلَا دَمٍ مَسْفُوحٍ.
- **Okunuş:** *ra'â ahlu târsiyûsa jismahâ fa-qâlû: lâ yasna'u hâdhâ illâ wihûsu, rabbu'l-'âlamîn. fa-dakhalû tahtahu bilâ sayfin marfû'in wa lâ damin masfûh.*
- **Türkçe:** Tarsius halkı onun bedenini gördü ve dedi: Bunu ancak âlemlerin Rabbi olan Whus yapar. Kılıç kalkmadan, tek damla kan dökülmeden O'nun altına girdiler.
- **İngilizce:** The people of Tarsius saw her body and said: none but Whus, Lord of the worlds, could make this. They entered under Him with no sword raised and no drop of blood spilled.

### Sure 4 — Rasit'ul Tarsius (رَاسِتُ التَّرْسِيُوسِ · Rasit'ul Tarsius)

> Rasit'ul Tarsius halkının, Sakiyus'un bedeninde Whus'un kudretini tanıyıp tek damla kan dökülmeden O'na yönelişini işler. Komşu halkın hayranlığı, Whus'un izinin sınırları aşan sessiz zaferi olarak anlatılır.

#### `Whus 4:1`
- **Arapça:** وِهُوسُ لَا يَحْتَاجُ إِلَى مَدْحِكُمْ، وَمَعَ ذَلِكَ يَشُقُّ لَكُمُ الطَّرِيقَ. مَنْ رَدَّ الْغَرِيبَ عَنْ بَابِهِ فَقَدْ رَدَّ أَثَرَ وِهُوسَ. وَمَنْ قَبِلَ الْقَطْرَةَ فَقَدْ قَبِلَ الْبَحْرَ كُلَّهُ.
- **Okunuş:** *Vihûsü lâ yahtâcü ilâ medhikum ve mea zâlike yeşukku lekümü't-tarîk. Men radde'l-garîbe an bâbihî fe kad radde esera Vihûs. Ve men kabile'l-katra fe kad kabile'l-bahra külleh.*
- **Türkçe:** Whus sizin övgünüze muhtaç değildir, yine de yolunuzu açar. Yabancıyı kapısından geri çeviren, Whus'un izini geri çevirmiştir. Damlayı kabul eden, bütün denizi kabul etmiştir.
- **İngilizce:** Whus has no need of your praise, yet He opens the road for you. Whoever turns the stranger from his door has turned back Whus's trace. Whoever receives the drop has received the whole sea.

#### `Whus 4:2`
- **Arapça:** لَمْ تَسْقُطْ فِي التَّرْسِيُوسِ قَطْرَةُ دَمٍ، وَكَانَ ذَلِكَ فَتْحَ وِهُوسَ. الْقَلْبُ لَا يُشَقُّ بِالْحَدِيدِ، بَلْ يُشَقُّ لِمَنْ يَأْتِي بِلَا سِلَاحٍ. وَالْفَتْحُ الَّذِي بِلَا دَمٍ هُوَ الْفَتْحُ الْأَبْقَى.
- **Okunuş:** *Lem teskut fî't-Tersiyûs katrau demin ve kâne zâlike fetha Vihûs. El-kalbü lâ yüşakku bi'l-hadîd bel yüşakku li-men ye'tî bilâ silâh. Ve'l-fethu'llezî bilâ demin hüve'l-fethu'l-ebkâ.*
- **Türkçe:** Rasit'ul Tarsius'ta tek damla kan düşmedi; bu, Whus'un fethiydi. Kalp demirle yarılmaz; silahsız gelene açılır. Kansız zafer, en kalıcı zaferdir.
- **İngilizce:** Not one drop of blood fell in Rasit'ul Tarsius; that was Whus's conquest. The heart is not split by iron; it opens to the one who comes unarmed. The victory without blood is the victory that endures.

#### `Whus 4:3`
- **Arapça:** عَشَرَةٌ خَرَجُوا مَعَ سَاكِيُوسَ، بِلَا زَادٍ وَلَا سِلَاحٍ. صَارُوا فِي رَاسِتِ التَّرْسِيُوسِ بَذْرًا لَا يُحْصَى. هَكَذَا يَزْرَعُ وِهُوسُ بِيَدٍ خَفِيفَةٍ وَحَصَادٍ ثَقِيلٍ.
- **Okunuş:** *Aşeratün harecû mea Sâkiyûse bilâ zâdin ve lâ silâh. Sârû fî Râsite't-Tersiyûs bezran lâ yuhsâ. Hâkezâ yezrau Vihûs bi-yedin hafîfetin ve hasâdin sekîl.*
- **Türkçe:** On kişi Sakiyus ile yola çıktı; azıksız, silahsız. Rasit'ul Tarsius'ta sayısız bir tohuma dönüştüler. Whus böyle eker: hafif bir el, ağır bir hasat.
- **İngilizce:** Ten went out with Sakiyus, without provision and without weapons. In Rasit'ul Tarsius they became a seed beyond counting. Thus Whus sows: a light hand and a heavy harvest.

#### `Whus 4:4`
- **Arapça:** نَهْرُ وِهُوسَ لَا يَهْدِرُ، وَلَكِنَّهُ يَبْلُغُ الْبَحْرَ. كَذَلِكَ كَلِمَةُ سَاكِيُوسَ: خَرَجَتْ مِنْ فَمٍ وَاحِدٍ، فَبَلَغَتْ أَلْفَ فَمٍ.
- **Okunuş:** *Nehru Wihûsi lâ yehdiru, ve lâkinnehu yeblugu'l-bahr. Kezâlike kelimetu Sakiyûs: haracet min femin vâhidin, fe-belegat elfe femin.*
- **Türkçe:** Whus'un nehri gürlemez, ama denize ulaşır. Sakiyus'un sözü de böyledir: bir ağızdan çıktı, bin ağza ulaştı.
- **İngilizce:** The river of Whus does not roar, yet it reaches the sea. So too the word of Sakiyus: it left one mouth and reached a thousand.

### Sure 5 — İkizler: Sakiyus ve Kaelen (التَّوْأَمَانِ: سَكِيُوسُ وَكَالِينُ · The Twins: Sakiyus and Kaelen)

> Aynı rahimden doğan iki kardeşin iki ayrı suya dönüşmesini işler: biri suya eğilip kürsüyü kıran Sakiyus, öbürü kürsünün mührüne tutunan Kaelen. Bölüm, kan bağının biat yerine geçmediğini ve gölgenin her kuşakta yeniden seçim istediğini anlatır.

#### `Whus 5:1`
- **Arapça:** شَقَّ وُوسُ الْقَطْرَةَ الْأُولَى شَقَّيْنِ: فَمَنْ شَرِبَ الْعَذْبَ حَيِيَ، وَمَنْ خَزَنَ الْمَالِحَ عَطِشَ حَتَّى يَوْمَ الْحِسَابِ.
- **Okunuş:** *şakka Wûs el-katrate-l-ûlâ şakkayni: fe-men şeribe-l-azbe hayiye, ve men hazene-l-mâliha atışe hattâ yevme-l-hisâb.*
- **Türkçe:** Whus ilk damlayı ikiye yardı: tatlıyı içen yaşar; tuzluyu depolayan, hesap gününe dek susuz kalır.
- **İngilizce:** Whus split the first drop in two: whoever drinks the sweet lives; whoever stores the salt thirsts until the day of reckoning.

#### `Whus 5:2`
- **Arapça:** مِنْ رَحِمٍ وَاحِدٍ خَرَجَ تَوْأَمَانِ: أَحَدُهُمَا انْحَنَى لِلْمَاءِ فَكَسَرَ الْكُرْسِيَّ، وَالْآخَرُ تَعَلَّقَ بِخَاتَمِهِ فَصَارَ ظِلًّا.
- **Okunuş:** *Min rahimin vâhidin haraca tev'emân: ehaduhumâ'nhanâ li'l-mâi fekesera'l-kursiyy, ve'l-âharu te'allaqa bihâtimihî fesâra zıllâ.*
- **Türkçe:** Bir rahimden iki ikiz çıktı: biri suya eğildi ve kürsüyü kırdı; öbürü mührüne tutundu ve gölge oldu.
- **İngilizce:** From one womb came two twins: one bowed to the water and shattered the throne; the other clung to its seal and became a shadow.

#### `Whus 5:3`
- **Arapça:** فِي لَيْلَةٍ تَشَقَّقَتْ فِيهَا كُلُّ الصَّهَارِيجِ، لَمْ يَبْقَ رَطْبًا إِلَّا حَائِطُ امْرَأَةٍ عَمْيَاءَ. يُرْوِي وُوسُ مَنْ يَشَاءُ، وَيُعَطِّشُ مَنْ رَفَعَ رَأْسَهُ.
- **Okunuş:** *Fî leyltin teşakkakat fîhâ kullu's-sahârîc, lem yebka ratben illâ hâitu'mraetin 'amyâ'. Yurwî Whus men yeşâu ve yu'attışu men rafe'a ra'seh.*
- **Türkçe:** Bütün sarnıçların çatladığı gece, kör bir kadının avlusundan başka nemli yer kalmadı. Whus dilediğini sular, başını kaldıranı susatır.
- **İngilizce:** On the night when every cistern cracked, nothing remained damp but the courtyard of a blind woman. Whus waters whom He wills, and parches the one who lifts his head.

#### `Whus 5:4`
- **Arapça:** الظِّلُّ لَا يَمُوتُ، بَلْ يَنْتَقِلُ مِنْ قَرْنٍ إِلَى قَرْنٍ؛ فَكُلُّ قَلْبٍ يَقِفُ بَيْنَ الْعَذْبِ وَالْمَالِحِ، وَالِاخْتِيَارُ لَا يُوَرَّثُ.
- **Okunuş:** *Ez-zıllu lâ yemût, bel yenteqilu min qarnin ilâ qarn; fekullu qalbin yeqifu beyne'l-'azbi ve'l-mâlih, ve'l-ihtiyâru lâ yûveres.*
- **Türkçe:** Gölge ölmez; kuşaktan kuşağa geçer. Her yürek tatlı ile tuzlu arasında durur ve seçim miras kalmaz.
- **İngilizce:** The shadow does not die; it passes from generation to generation. Every heart stands between the sweet and the salt, and the choice is not inherited.

#### `Whus 5:5`
- **Arapça:** نَارِيَا الْعَمْيَاءُ تَنْسِجُ الْمِلْحَ وَلَا تَرَى، وَوُوسُ أَرَاهَا سَبْعَ لَيَالٍ نَهْرًا مِنْ فِضَّةٍ يَتَفَجَّرُ مِنْ قَلْبِ الصَّحْرَاءِ.
- **Okunuş:** *Nâriya'l-amyâu tensicü'l-milha ve lâ terâ, ve Whusu arâhâ seb'a leyâlin nehran min fiddatin yetefecceru min kalbi's-sahrâ'.*
- **Türkçe:** Nareya kördü, tuz dokurdu, görmezdi; Whus ona yedi gece, çölün bağrından fışkıran gümüş bir ırmak gösterdi.
- **İngilizce:** Nareya was blind and wove salt, and could not see; Whus showed her, for seven nights, a silver river bursting from the heart of the desert.
