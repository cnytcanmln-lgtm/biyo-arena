# BIYO-ARENA SEYIR DEFTERI (DEVIR TESLIM BAYRAGI)

## Projenin Mevcut Durumu (16 Aralik 2026)
- **Canli Adres:** https://cnytcanmln-lgtm.github.io/biyo-arena/
- **Giris Portali (`index.html`):** Misafir modu + `OGR-01`..`OGR-30` FNV-1a hashli 4 haneli PIN girisi + 5 bolum karti aktif.
- **Telemetri (`biyo_logger.js`):** Altyapi hazir; `BIYO_LOG_URL` saha uygulamasi baslayana kadar bos (pasif).

## Tamamlanan Bolumler
1. **Senaryo 1 (`evrim_arenasi_senaryo1.html`):** Bakteri kolonisi, antibiyotik direnci, mutasyon/dogal secilim simule edildi. 53 adet `edge-tts` MP3 (`assets/sesler/`) baglandi.
2. **Senaryo 2 - Bolum 2.1 (`biyo_arena_senaryo2_bolum1.html`):** Kepler-9 Bio-Dome, modifikasyon vs. kalitsallik ve mitoz/sicaklik senaryosu tamamlandi (5 gomulu karakter/arka plan gorseli mevcut).
3. **Senaryo 2 - Bolum 2.2 (`biyo_arena_senaryo2_bolum2.html`):**
   - Asama 1A: Embriyo radyasyon dozu + canli DNA baz cifti monitoru + 30 gunluk dairesel gebelik sayaci.
   - Asama 1A -> 1B: 2 turlu "Mayoz Sansi" tuzagi ile vucut hucresi vs. ureme hucresi mutasyonu farkindaligi.
   - Asama 2: Alfa-Kutup erkek bireyi + interaktif Mayoz (`2n=44 -> n=22`, Crossing Over) + 10 farkli 3D tavsan.
   - Asama 3 & 4: -15 C Dogal Secilim + 11 tavsanlik Varyasyon kolonisi + PhET tarzi populasyon grafigi + 3D Raycaster ile obur tavsan ayiklama (Yapay Secilim / Islah).
   - Kadin/erkek `edge-tts` sesleri (`assets/sesler_s2/`) eklendi.

## Bilinen Sorunlar ve Oncelikli Hedefler (Sira Sende!)
1. **[ACIL BUG - OGRENCI GERI BILDIRIMI] Senaryo 1 Besin/Cogalma Mantigi:** Ogrenciler Senaryo 1'de bakteri sayisinin **besin damlatilmasa bile arttigini** bildirdi. Besin eklenmeden cogalma olmamasi (veya mevcut dogal ureme dongusunun besin kontrolune baglanmasi) gerekiyor.
2. **Gorsel Gercekcilik ve Atmosfer Yukseltmesi:**
   - Senaryo 1 petri kabi, bakteri modelleri/bolunme animasyonu ve besin/antibiyotik efektlerinin daha gercekci ve surukleyici hale getirilmesi.
   - Bolum 2.1 ve 2.2'de 3D tavsanlarin (kulak, tuy, yag dokusu farklari), Kepler-9 Bio-Dome bitki ortusunun (obur tavsanlarin yedigi bitkiler) ve mayoz/DNA gorsellerinin estetik ve bilimsel olarak guclendirilmesi.
3. **Akilli Tahta & Tablet Uyumlulugu:** Sinif ici akilli tahta ve mobil ekranlarda buton/panel cakismalarinin tespiti.
4. **Saha Oncesi Bekleyenler (Simdilik Dokunma):** `<!--TEST_NAV-->` hizli gecis butonlari saha testi oncesi tek komutla temizlenecek; `BIYO_LOG_URL` daha sonra baglanacak.
---

## BAYRAK YARISI (4 ETAPLI AJAN DEVİR TESLİM PLANI)
Her ajan yalnizca kendi etabindaki gorevi yapar, bitirince kutuyu `[x]` isaretler ve en alta kisa bir **Devir Teslim Notu** birakir.

- [x] **ETAP 1 (Kilo Code):** Tam analiz (`ANALIZ_RAPORU.md`) + `evrim_arenasi_senaryo1.html` besin/bakteri cogalma hatasini duzelt.
- [x] **ETAP 2 (OpenCode):** Laboratuvar modallarini sinematiklestir (lazer/isik, hareketli Mayoz kromozomlari) + akilli tahta/mobil responsive cilasi.
- [x] **ETAP 3 (Cline):** 3B tavsan organik animasyonlari (nefes, kulak, soguk buhari) + obur tavsanlarin yedigi 3B bitkiler.
- [ ] **ETAP 4 (Antigravity - Final):** Canli tarayici uctan uca test (7. sinif ogrencisi gozuyle hata avi) + son cila.

### Devir Teslim Kayitlari
*(Her ajan isi bitince su formatla ekler: `[Tarih - Ajan Adi - Etap X] Yapilanlar / Degisen Dosyalar / Siradaki Ajana Uyari`)*
[16 Aralık 2026 - Junie - Etap 1] Besinsiz mitoz engellendi; her bölünmede kullanılabilir besin enerjisi tüketiliyor ve doğrulama/Beta uyarıları besin koşuluna bağlandı. Değişen dosyalar: `evrim_arenasi_senaryo1.html`, `SEYIR_DEFTERI.md`. Sıradaki: Etap 2.
[17 Aralık 2026 - Junie] Isı deneyinde DNA karşılaştırması ve mevcut Mert repliği quiz geri bildirimine ertelendi; mutant adları ses ilerledikçe gösteriliyor, mutant testinde besin aracı etkinleştirildi ve ilgili otomatik geçişler replik bitimine bağlandı. Beta yüksek radyasyon konuşmasında eksik `replikId` nedeniyle yeni MP3 eklemek yerine TTS yedeği kullanıldı; mevcut diyaloglar ve MP3 eşleşmeleri korunuyor. Bölüm 2.1 final özeti konuşma bitince açılıyor ve sahne/sayfa geçişlerinde etkin ses durduruluyor. Değişen dosyalar: `evrim_arenasi_senaryo1.html`, `biyo_arena_senaryo2_bolum1.html`, `SEYIR_DEFTERI.md`.
[18 Aralık 2026 - Junie - Etap 2/3] Bölüm 2.2 radyasyon tüplerine kısa tarama/lazer parlaması, Crossing Over adımına homolog kromozomların yaklaşma ve uç parça renk değişimini gösteren animasyon eklendi; son Mayoz görseli başlangıç hücresindeki `2n=44 → n=22` yarılanmasını ve döllenmeyle yeniden `2n=44` oluşmasını birlikte gösteriyor. Doz planları ve quiz/buton sırası değiştirilmedi. Bölüm 2.1/2.2 tavşanlarına yumuşak sıçrama, esneme ve dinlenme nefesi; yalnızca -15 °C sahnesinde seyrek ağız buharı eklendi. Bölüm 2.2’de kulak/yağ farkı belirginleştirildi, etap 4 için düşük poligonlu bitkiler oluşturuldu ve mevcut `plantHealth` değerine göre boyut/renkleri kademeli değişiyor; obur bireyler ağız hizasına yaklaşarak yeme hareketi yapıyor, kırmızı halka ve Raycaster ile ayırma korunuyor. Üç sayfada düşük ekran/modal kaydırması ve en az 44 px dokunma hedefleri düzenlendi; Senaryo 1’de yakınlaştırmayı engelleyen viewport kısıtı kaldırıldı. Değişen dosyalar: `biyo_arena_senaryo2_bolum1.html`, `biyo_arena_senaryo2_bolum2.html`, `evrim_arenasi_senaryo1.html`, `SEYIR_DEFTERI.md`. Koruma: diyalog dizeleri, `replikId`, `cleanForSpeech()`, MP3 varlıkları ve `biyo_logger.js` değiştirilmedi. Sıradaki: Etap 4; 360 px telefon ve 1280×720 akıllı tahtada gerçek tarayıcı kontrolü, özellikle modal kaydırması ve bitki/tavşan etkileşimi.
[19 Aralık 2026 - Junie] Senaryo 2.3 “Gizli Genin Sırrı” için A–D etkileşim akışı, 3B tavşan/gen tarama ve Punnett etkinlikleri, KeDiGeNi/DNA onarımı, FNV-1a MP3 araması ve TTS yedeği eklendi. Görseller Bölüm 2.2’nin gömülü verilerinden aynı kaynakta yükleniyor; `assets/sesler_s2_b3/` şu anda depoda bulunmadığından sesler MP3 eklenene kadar TTS’e düşer. Portal kartı ve Bölüm 2.2 final bağlantısı eklendi; mevcut 2.2 diyalog ve ses kodu korunmuştur. Değişen dosyalar: `biyo_arena_senaryo2_bolum3.html`, `index.html`, `biyo_arena_senaryo2_bolum2.html`, `SEYIR_DEFTERI.md`. Doğrulama: kullanıcı kısıtı nedeniyle terminal/komut veya tarayıcı testi çalıştırılmadı; 360 px ve 1280×720 ekranlarda görsel kontrol takip işidir.
[19 Aralık 2026 - Junie - Takip] Finaldeki `biyo_arena_senaryo3.html` bağlantısının hedef dosyası mevcut kök dosya listesinde bulunmuyor; bağlantının çalışması için Senaryo 3 sayfası ayrıca eklenmelidir.
[19 Aralık 2026 - Junie - Senaryo 3] Final görevinde −35°C fırtına/ıslah zaman çıkmazı, üç adımlı antifriz geni aktarımı ve bitki testi, klonlama çeşitlilik tartışması, serbest sıralı beş anı kartı ve mezuniyet sertifikası oluşturuldu. Senaryo 3 portal kartı eklendi; tasarım 360 px ve 1280×720 hedeflerine göre düzenlendi, 2.2’den gömülü ekip/kubbe görselleri yükleniyor. Yeni sesler için `assets/sesler_s3/` FNV-1a MP3 araması ve TTS yedeği ile `biyo_logger.js` bağlantısı kullanılıyor; ses klasörü henüz bulunmadığından replikler TTS’e düşer. Değişen dosyalar: `biyo_arena_senaryo3.html`, `index.html`, `SEYIR_DEFTERI.md`. Terminal/shell/git/node ve tarayıcı testi kullanıcı kısıtı nedeniyle çalıştırılmadı; ekranlarda görsel kontrol takip işidir.