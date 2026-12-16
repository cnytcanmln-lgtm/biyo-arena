# BIYO-ARENA PROJE ANAYASASI (DEGISTIRILEMEZ KURALLAR)

Bu repo, 7. ve 8. sinif MEB Fen Bilimleri kazanimlari icin hazirlanan bir TUBITAK 2204-B / MEB AYSE ("Kaybederken Ogrenme" / Productive Failure) bilimsel arastirma oyunudur. Kodda yapilacak her degisiklik asagidaki kurallara uymak zorundadir:

## 1. Pedagojik ve Bilimsel Kirmizi Cizgiler
- **MEB Mufredat Sadakati:** Mitoz, Mayoz (Parca Degisimi / Crossing Over), Mutasyon, Modifikasyon, Dogal Secilim, Adaptasyon, Varyasyon ve Yapay Secilim (Islah) kavramlarinda kavram yanilgisina yol acacak hicbir kisayol veya gorsel eklenemez.
- **Diyalog ve Hitap Dili:** Oyuncuya daima **"Bas Arastirmacim"** diye hitap edilir. Asistanlar emir kipi ("tiklayin, basin, yapin") kullanmaz; kontrolun ogrencide oldugu liderlik dili korunur.
- **Hassas Dil:** Elenen canlilar icin asla "oldu / yazik oldu" denmez; **"hayatta kalamadi"** ifadesi kullanilir.
- **Dr. Elif'in Yanlis Cevap Mudahaleleri:** Quizlerde ogrenci yanlis sikki sectiginde Dr. Elif'in ogrenciyi mahcup etmeyen sakaci yonlendirmeleri silinemez veya sertlestirilemez.

## 2. Ses Dosyalari ve Hash Korumasi (KRITIK)
- `assets/sesler/` (Senaryo 1) ve `assets/sesler_s2/` (Bolum 2.2) klasorlerindeki studio MP3'ler, diyalog metinlerinin **FNV-1a hash** degerine gore calar.
- **Kural:** Mevcut diyalog metinlerinde tek bir harf, bosluk veya noktalama isareti degistirilirse ses dosyasi eslesmez ve tarayici robotik TTS'e duser. Onay almadan mevcut diyalog stringlerine ve `cleanForSpeech()` fonksiyonuna dokunma.

## 3. Arastirma Verisi ve Gizlilik (MEB EK-4)
- `index.html` icindeki `OGR-01`..`OGR-30` hashli PIN girisi ve `biyo_logger.js` mantigi korunur.
- Asla gercek ogrenci adi, e-posta veya kisisel veri toplanmaz. Misafir/Test modunda sifir veri kaydedilir.
- Repo **Public** oldugu icin gizli PIN listesi veya kisisel anahtarlar asla repoya eklenmez.

## 4. Mimari ve Calisma Disiplini
- Oyun tamamen statik (HTML + Vanilla JS + Three.js + Tailwind) olarak **GitHub Pages** uzerinde build adimi olmadan calismalidir (npm/webpack/bundler ekleme).
- Once **analiz ve plan** sun; kullanici onayi olmadan HTML/JS dosyalarinda degisiklik yapma.
- Her degisiklikten sonra degisen dosyalari ve nedenini `SEYIR_DEFTERI.md` sonuna kisa bir madde olarak ekle.