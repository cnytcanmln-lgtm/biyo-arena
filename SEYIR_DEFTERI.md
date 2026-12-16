# BIYO-ARENA SEYIR DEFTERI (DEVIR TESLIM BAYRAGI)

## Projenin Mevcut Durumu (16 Aralik 2026)
- **Canli Adres:** https://cnytcanmln-lgtm.github.io/biyo-arena/
- **Giris Portali (`index.html`):** Misafir modu + `OGR-01`..`OGR-30` FNV-1a hashli 4 haneli PIN girisi + 3 bolum karti aktif.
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

- [ ] **ETAP 1 (Kilo Code):** Tam analiz (`ANALIZ_RAPORU.md`) + `evrim_arenasi_senaryo1.html` besin/bakteri cogalma hatasini duzelt.
- [ ] **ETAP 2 (OpenCode):** Laboratuvar modallarini sinematiklestir (lazer/isik, hareketli Mayoz kromozomlari) + akilli tahta/mobil responsive cilasi.
- [ ] **ETAP 3 (Cline):** 3B tavsan organik animasyonlari (nefes, kulak, soguk buhari) + obur tavsanlarin yedigi 3B bitkiler.
- [ ] **ETAP 4 (Antigravity - Final):** Canli tarayici uctan uca test (7. sinif ogrencisi gozuyle hata avi) + son cila.

### Devir Teslim Kayitlari
*(Her ajan isi bitince su formatla ekler: `[Tarih - Ajan Adi - Etap X] Yapilanlar / Degisen Dosyalar / Siradaki Ajana Uyari`)*