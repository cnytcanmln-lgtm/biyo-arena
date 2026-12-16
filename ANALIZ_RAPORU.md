# Biyo-Arena — Derin Analiz ve Öncelikli Yol Haritası

**Tarih:** 16 Aralık 2026  
**Kapsam:** `ANAYASA.md` ve `SEYIR_DEFTERI.md` okunduktan sonra yalnızca analiz yapıldı. Bu turda HTML/JS, MP3, `biyo_logger.js` ve diğer proje dosyaları değiştirilmedi.

## 1. Senaryo 1 — Besin ve bakteri çoğalma hatası

### Kod akışı ve kök neden

- `evrim_arenasi_senaryo1.html:781–808` içindeki `KURALLAR` başlangıç nüfusunu 5, temel bölünme olasılığını `0.34`, besin yarıçapını `3.1`, besin çarpanını `2.6`, besin enerjisini `10` ve ömrünü `15` saniye belirliyor.
- `Simulation.sifirla()` (`:842–880`) `besinler` dizisini boş başlatıyor (`:850–852`), buna rağmen başlangıçtaki beş hücreyi ekliyor (`:876–880`). Bu, besin eklenmeden önce de çoğalmanın mümkün olduğu ortamı kuruyor.
- Besin `besinEkle()` (`:1010–1016`) ile ekleniyor. Hücreler en yakındaki besine yöneliyor (`:1218–1232`), fakat besinin yakında olması çoğalmanın şartı değil.
- Besinlerin ömrü `Simulation.adim()` içinde azalıyor ve ömrü/enerjisi bitenler siliniyor (`:1085–1099`). Bu, hücrelerin bölünmesini durdurmuyor.
- Kök neden `Simulation.adim()` içindeki “Mitoz Bölünme” bloğu (`:1248–1268`): `bolunebilir` fazlarda (`:1249`) zararlı olmayan hücre, nüfus sınırına gelmediyse bölünebilir (`:1250`). Varsayılan oran doğrudan `BOLUNME_OLASILIGI` (`:1251`); besin sadece bu oranı yükseltiyor (`:1254`). Besin enerjisi ancak bölünme gerçekleştiğinde ve besin yakınsa tüketiliyor (`:1258–1261`). Dolayısıyla besinsiz durumda oran sıfırlanmadığı için popülasyon artıyor.
- Beta krizinde bu durum daha belirgin: `betaKriziKur()` besinleri boşaltıyor (`:924–938`, özellikle `:932`) ve faza özel `0.45` bölünme oranı atıyor (`:1252–1254`). Besinsiz çoğalma bu fazda da açıkça mümkün.
- Zamanlayıcı açısından çoğalma `setInterval` ile yürümüyor. `dongu()` her karede `requestAnimationFrame` çağırıp `sim.adim(...)` çalıştırıyor (`:2417–2436`). Senaryo 1’de bulunan `setInterval` kullanımları quiz geri bildirim beklemeleri (`:2199`, `:2255`); çoğalma döngüsü değiller. `setTimeout` çağrıları da ses/diyalog ve sahne geçişlerinde kullanılıyor.

### En temiz düzeltme planı

1. Besini çoğalma çarpanı olmaktan çıkarıp **çoğalmanın önkoşulu** yapın: canlı hücrenin besin yarıçapında (`BESIN_YARICAP`) ve enerjisi sıfırdan büyük bir besin bulunmuyorsa bölünme adımı yavru üretmemeli. Kontrol, temel oran ve faza özel çarpanlar uygulanmadan önce çalışmalı; bu sayede hiçbir faz besinsiz çoğalma istisnası yaratmaz.
2. Bölünme gerçekleştiğinde besin enerjisini düşürün; enerjisi sıfırlanmış besin aynı karede başka hücrelerce yeniden kullanılmamalı. Besin yokken popülasyon artmamalı; besin verildiğinde mevcut sıcaklık, mutasyon, direnç ve maksimum nüfus kuralları çalışmaya devam etmeli.
3. Mevcut `BOLUNME_OLASILIGI`, hareket, enzim saldırısı ve faz sürelerini gereksiz yere değiştirmeyin. Bu, davranış değişikliğini besin-bağımlı mitozla sınırlar.
4. **Diyalog tutarlılığı:** Bölünme iddiası taşıyan metinleri değiştirmeden koruyun; fakat metnin söylendiği kod yolunu besin varlığıyla uyumlu hale getirin. Örneğin Beta krizindeki ısı geri bildirimi (`:2356–2364`) ve besin geri bildirimi (`:2391–2400`) ile doğrulama aşamasındaki “çoğalmaya devam ediyorlar” ifadesi (`:1313–1325`, özellikle `:1319`) besinsiz durumda yanlış olur. Bu satırların tetiklenmesi yalnızca ilgili fazda kullanılabilir besin varsa sürmeli; görünür besin yokken gizli/otomatik besin eklenmemeli. `bol_besin` mini deneyinde besin zaten açıkça ekleniyor (`:884–900`), bu yol korunmalı.

### Ses ve diyalog koruması

- `HibritSesMotoru.replikOynat()` (`:632–660`) kendisine verilen `replikId` ile `./assets/sesler/{replikId}.mp3` yolunu kuruyor (`:649–655`). Diyalog metni ayrıca tarayıcı TTS modunda kullanılıyor (`:635–647`). Senaryo 1’de oyun kodu ses dosyası adını diyalog hash’inden üretmiyor; eşleme açık `replikId` alanlarıyla yapılıyor (`:688–698` ve devamındaki sahne/otopsi nesneleri).
- `assets/sesler/` altında 57 MP3 bulundu. Bu rapor dosyaların ses içeriğini veya her replikle birebir hash eşleşmesini yeniden üretip doğrulamadı. Anayasa’da tarif edilen FNV-1a ses eşlemesi ile mevcut kodun açık `replikId` eşlemesi arasında incelenmesi gereken bir fark var: depodaki `fnv1a()` fonksiyonu `index.html:82–84` içinde PIN doğrulamasında kullanılıyor; Senaryo 1 ses motorunda FNV hesaplama veya `cleanForSpeech()` bulunmuyor. `cleanForSpeech()` Senaryo 2.1’de (`biyo_arena_senaryo2_bolum1.html:533–535`) mevcut.
- Bu nedenle ilerideki düzeltmede mevcut diyalog dizeleri, `replikId` değerleri, `replikOynat()`, MP3 dosyaları ve `cleanForSpeech()` değiştirilmemeli; dosya adları yeniden adlandırılmamalı veya yeniden kodlanmamalı. Önerilen simülasyon değişikliği ses varlıklarına dokunmadan yapılabilir. Hash sözleşmesinin gerçek uygulaması konusunda nihai ses doğrulaması öncesinde bu dokümantasyon/kod farkı ayrıca açıklığa kavuşturulmalı.

## 2. Görsel ve oynanış yükseltmesi — öncelikli yol haritası

### Öncelik 1 — Radyasyon ve Mayoz laboratuvar modalları

- **Dosya:** `biyo_arena_senaryo2_bolum2.html`.
- Radyasyon modalı `:196–288`; örnek ışınlama ve DNA sonucunu güncelleme `zapOneTube()` içinde `:1133–1157`, buton akışı `:1177` ve devamında. Her tıklanan örneğe hizalı kısa bir ışın/lazer parlaması, hedef vurgusu ve ölçüm taraması eklenebilir. Efekt yalnızca görsel olmalı; `tubePlans`, mutasyon olasılıkları, seçilen doz ve DNA monitörü sonuçlarını değiştirmemeli. Düşük/orta/yüksek doz sonuçları mevcut düzenleriyle kalmalı; lazer görseli “radyasyon daima yararlıdır” izlenimi vermemeli.
- Mayoz modalındaki mevcut kromozom kartları `#meiosis-visual` içinde statik HTML (`:312–342`); Crossing Over tıklaması bunları emoji/sonuç kartlarıyla aniden değiştiriyor (`:1477–1489`). Bu alan aşamalı animasyon için kullanılmalı: homologların eşleşmesi, aynı konumdaki parçaların karşılıklı değişmesi, ardından Mayoz I/II ile haploid `n=22` oluşumu ve döllenmeyle `2n=44` geri dönüşü. Mevcut adım sırası ve sonuç/quiz akışı (`:1464–1503`) korunmalı; animasyon kromozomların gelişigüzel parçalanması veya crossing over’ın mutasyon olduğu yanılgısını üretmemeli.

### Öncelik 2 — Tavşanlara organik hareket ve görünür bitki etkileşimi

- **Bölüm 2.1:** `createRabbit()` `biyo_arena_senaryo2_bolum1.html:651` civarında; tavşanların hareketi ve kulak salınımı `:903–981`, kar parçacıkları `:873–883`, ana animasyon `:971–997`. Kulak hareketi ve sıçrama zaten var; bunları tekrarlamak yerine dinlenme anında küçük nefes hareketi ve yalnızca soğuk sahnede kısa, seyrek buhar parçacığı eklenmesi öncelikli. Mevcut kar efektinden ayrı ve performans bütçeli olmalı.
- **Bölüm 2.2:** `createRabbit()` `biyo_arena_senaryo2_bolum2.html:629` civarında; kulak salınımı, titreme ve sıçrama `:758–805`, kar parçacıkları `:738–744`. Nefes/buhar aynı Three.js animasyon döngüsüne eklenebilir; kısa/uzun kulak ile kalın/ince yağ özelliklerini veren mevcut model (`:643–680`) değişmemeli. Soğuk buharı bireyin kalıtsal özelliği gibi gösterilmemeli.
- **3B bitkiler:** Şu an `plant-meter-card` yalnızca arayüz sayacı (`:182–192`); `plantHealth` başlangıç değeri ve `plantTimer` state’i `:819–823`, sayaç tüketimi ise `stage4_oburCrisis()` içinde `:1604–1621`. Obur tavşanlarda kırmızı halka (`createRabbit`, `:691–698`) ve seçim için raycaster (`:718–736`) var, fakat 3B bitki modeli veya tavşanın bitki yeme animasyonu görünmüyor. Önce az sayıda düşük poligonlu bitki modelini Three.js sahnesine ekleyin; mevcut bitki sağlığı değerini bitki görünümüyle eşleyin ve yalnızca obur bireyleri kısa yeme animasyonuna bağlayın. Obur tavşanı ayırma etkileşimi ve yapay seçilim sonucu aynı kalmalı; sayaç, görünür bitki azalmasını yansıtmalı.

### Öncelik 3 — Telefon ve akıllı tahta uyumluluğu

1. **Senaryo 1 (`evrim_arenasi_senaryo1.html`):** Mobil görünümde zoom’u kapatan viewport ayarı `:5`; sabit HUD/alt araç çubuğu `:133–137`, `:214–224`; modallar `:240–250`; yalnızca dar bir mobil düzenleme kümesi `:354–362`. Besin/UV için pointer akışı `:2385–2409`, çizim boyutlandırma dinleyicisi `:2409`. Önce HUD, besin araçları ve canlı diyalog dock’unun aynı ekranda çakışmasını 360 px telefon ve 16:9 akıllı tahta ölçülerinde giderin; dokunma hedeflerini büyütün, yön değişiminde canvas ve pointer koordinatlarını tekrar eşleyin, erişilebilir yakınlaştırmayı engellemeyin.
2. **Bölüm 2.1 (`biyo_arena_senaryo2_bolum1.html`):** Tam ekran sahne/canvas `:114–120`, HUD `:131–150`, DNA modalı `:241–323`, diyalog dock’u `:325–398`; Three.js boyutlama `resizeRenderer()` `:888–896` ile pencere ölçüsüne bağlı. Telefon dikey/yatay dönüşünde panel ve modal kaydırmasını, akıllı tahtada HUD ile diyalog dock’unun üst üste gelmesini test edin; canvas ölçümünü kapsayıcı boyutuna dayanıklı hale getirin.
3. **Bölüm 2.2 (`biyo_arena_senaryo2_bolum2.html`):** Tam ekran sahne `:17–29`, radyasyon modalı `:197–288`, Mayoz modalı `:291–364`, diyalog dock’u `:366–398`; mobilde tüp/kromozom ızgaraları `:238–254`, `:322–342`; renderer resize `:747–751`, seçim pointer’ı `:718–736`. Düşük yükseklikte modal içi kaydırma, düğme satırlarının sarılması, 6/8/10 örnek ızgarası ve dokunmatik tavşan seçimi kontrol edilmeli.
4. Üç sayfa için ortak kabul matrisi: 360×800 telefon, 390×844 telefon, yatay tablet/akıllı tahta ve 1280×720 sınıf ekranı; modal aç/kapat, metin taşması, tüm düğmelere erişim, pointer/touch seçimi ve pencere/yön değişimi. Hareket azaltma tercihi ve düşük performanslı cihazlar için efekt yoğunluğu da sınanmalı.

## 3. Anayasa güvenlik, gizlilik ve pedagojik kontrolü

- **Ses:** Öneri MP3, diyalog, `replikId` ve `cleanForSpeech()` değiştirmiyor; ancak Anayasa’nın FNV ses eşlemesi iddiası ile Senaryo 1’de görülen statik `replikId` akışı farklı. Bu nedenle bu rapor “MP3 hash’leri %100 doğrulandı” iddiasında bulunmuyor. Hash politikasının neye uygulandığı netleşmeden varlık eşlemesi için kesin onay verilemez.
- **Telemetri/gizlilik:** `biyo_logger.js:3` içindeki `BIYO_LOG_URL` boş. `:14–15` yalnızca araştırma modu, mevcut kod ve URL birlikte varsa devam ediyor; gönderilen alanlar `code`, sayfa, olay, süre ve zaman damgası (`:20–34`). Önerilen görsel/simülasyon planı logger’a, `index.html` PIN hashlerine veya kişisel veriye dokunmuyor; yeni telemetri alanı eklemiyor.
- **MEB pedagojik uygunluğu:** Görsel yükseltmeler mutasyon/modifikasyon ayrımını ve doğal/yapay seçilimi değiştirmemeli. Radyasyon efektleri mutasyonun sonucunu garanti etmemeli; Mayoz animasyonu crossing over ile kromozom sayısının yarıya inmesini birbirinden ayırmalı; tavşan animasyonları soğuğun bireyin genotipini değiştirdiği izlenimini vermemeli. Diyalog hitabı “Baş Araştırmacım” ve elenen canlılar için “hayatta kalamadı” kuralı korunmalı.
- **Kesinlik notu:** Bu tur analiz ve yol haritasıdır; henüz uygulanmış kod, tarayıcı testi veya ses hash testi yoktur. Dolayısıyla plan kapsam olarak logger/gizlilik ve pedagojik kurallara uyacak şekilde tasarlanmıştır, ancak uygulanmış değişiklikler için %100 uygunluk doğrulaması olduğu söylenemez. Uygulama öncesi ses-hash tanımındaki fark ve besinsiz fazlara bağlı mevcut diyalog koşulları ayrıca teyit edilmelidir.

## Sonuç

Birincil hata, besinin bölünmenin şartı değil yalnızca olasılık çarpanı olmasıdır. En güvenli düzeltme besini bütün bölünme yollarında gerçek önkoşul yapmak, besin enerjisini her yavru oluşumunda tüketmek ve çoğalma iddiası taşıyan mevcut diyalogları yalnızca koşullar doğru olduğunda tetiklemektir. Görsel yol haritası mevcut HTML içi Three.js/CSS yapısını kullanabilir; yeni paket, logger değişikliği veya kullanıcı verisi gerektirmez.