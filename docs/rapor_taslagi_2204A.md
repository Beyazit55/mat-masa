# TÜBİTAK 2204-A Rapor Taslağı: Mat-Masa

Dec 7, 2026 · @Beyaz-Sama

## Bu taslak nasıl kullanılır

Bu bir rapor değil, raporun iskeletidir. Her başlık altında ne yazılacağı, hangi bilginin elinizde olduğu ve hangisinin testlerden sonra geleceği notlar hâlinde duruyor. Raporu bu notlardan yola çıkarak kendi cümlelerinizle yazın.

- **Özgünlük:** 2204-A çağrısına göre proje öğrencilerin kendi özgün çalışması olmalı ve metinler daha önce yayımlanmış metinlerle benzerlik açısından taranıyor. TÜBİTAK'ın destek süreçlerinde üretken yapay zekâ kullanımını düzenleyen ayrı bir rehberi de var. Yapay zekâ desteğini nasıl beyan edeceğinizi danışman öğretmeninizle netleştirin.
- **Şablon:** Rapor, TÜBİTAK'ın web sitesindeki "Proje Yazım Şablonu" ile, Türkçe ve tek PDF olarak yüklenir. Bu taslaktaki başlık sırası rehberdeki sırayla aynıdır.
- **Sınırlar:** Proje adı en fazla 15 kelime, özet 150–250 kelime, raporun tamamı 2–20 sayfa. Ekip en fazla 3 öğrenci ve en fazla 1 danışmandan oluşur.
- **Önerilen ana alan: Teknolojik Tasarım.** Proje bir hipotezi sınamaktan çok bir ihtiyaca prototip üretiyor. Rehber, teknolojik tasarım sürecini şu adımlarla tanımlıyor: problemi tanımla, araştır, gereksinimleri belirle, seçenekleri üret ve seç, prototip yap, test et ve yeniden tasarla, sonuçları paylaş. Yöntem bölümü bu adımlara göre kuruldu. Alan başvurudan sonra değiştirilemez; seçimi danışmanınızla birlikte kesinleştirin.
- **Tarihler:** Başvurular 4 Ocak 2027 saat 17.30'da kapanıyor.
- **Kâğıt sürümüyle başvuruluyorsa:** İpuçları masaya değil ekrana gelir. "Ekransız", "projektör" ve "ışıkla" geçen adları ve cümleleri kullanmayın; projeksiyon sapması, kalibrasyon ve kalem ölçümlerini çıkarın. Yerlerine `olcum.py` sonuçları (tanıma oranı, konum hatası, işlem süresi), kart okuma, görev çalışma ve gecikme testleri gelir. Projektör "Öneriler" bölümüne yazılır.

## Proje adı ve özet

**Aday adlar** (en fazla 15 kelime; birini seçin veya kendiniz yazın):

1. Özel Gereksinimli Öğrenciler İçin Işıkla Yönlendiren Artırılmış Matematik Çalışma Masası
2. Ekransız Artırılmış Gerçeklik ile Diskalkuli ve DEHB'de Basamak Değeri Öğretimi
3. Kamera ve Projektörle Kâğıt Üzerinde Kademeli Destek Veren Matematik Masası

**Özet iskeleti** (rehbere göre özet; yöntemi, temel bulguları ve sonuçları kapsar, ayrıntı, yorum ve kaynak içermez). Her madde bir veya iki cümle:

1. Problem: diskalkuli ve DEHB'li öğrencilerin çok basamaklı işlemde takıldığı iki nokta; ekran tabanlı çözümlerin kâğıt-kalem çalışmasını dışarıda bırakması.
2. Çözüm: tepe kamerası ve mini projektörle masayı etkileşimli yüzeye çeviren sistem; ArUco etiketli kartlar, IR kalem, azalan destek.
3. Yöntem: teknolojik tasarım süreci; prototip, teknik ölçümler, öğretmen gözlemli pilot test.
4. Bulgular: \[testlerden sonra: tanıma doğruluğu, gecikme, kalibrasyon hatası, pilot test gözlemleri\]
5. Sonuç: \[testlerden sonra: sistemin hedeflere ne ölçüde ulaştığı\]

Özeti şimdi kısa bir taslak olarak yazıp en sonda bulgularla güncelleyin; rehber de bunu öneriyor.

**Anahtar kelimeler** (en fazla 5): diskalkuli, artırılmış gerçeklik, özel eğitim, bilgisayarlı görü, farklılaştırılmış öğretim

## Proje amacı ve giriş

### Proje Amacı

Rehber bu bölümde genel konu geçmişi değil; hedef, somut alt hedefler ve çözülen problem istiyor. Alt hedefleri ölçülebilir yazın, çünkü Bulgular bölümü bunları tek tek karşılayacak:

- Masadaki kartları \[≥ %95\] doğrulukla tanıyan ve ipucunu kartın etrafına \[≤ 5 mm\] sapmayla yansıtan bir sistem geliştirmek.
- Kalem dokunuşunu ve parmakla seçimi \[≤ 200 ms\] gecikmeyle algılamak.
- Üç görevde (eldeli toplama, çevre-alan, kesir) dört ipucu düzeyi ve dört erişilebilirlik profili sunmak.
- Sistemi özel eğitim öğretmenlerinin gözlemiyle pilot olarak denemek.

Köşeli parantezdeki hedef değerler öneridir; danışmanınızla belirleyin.

### Giriş

Rehber burada ilgili çalışmaların taranmasını, doldurulan boşluğu ve projenin farklılığını istiyor. Üç paragraf yeterli olabilir:

1. **Problem:** Diskalkuli ve DEHB'nin matematik öğreniminde yarattığı güçlükler; somut materyal ve kademeli desteğin önemi.
2. **Mevcut çözümler:** Tablet uygulamaları, somut materyaller, masaya yansıtan kamera-projektör sistemleri.
3. **Boşluk ve fark:** Mat-Masa ekran kullanmadan, öğrencinin kendi kâğıdı ve kartları üzerinde, düşük maliyetle ve azalan destekle çalışıyor.

**Okumaya başlanacak kaynaklar.** Bunları bulup okuyun ve bilgilerini doğrulayın; okumadığınız kaynağı rapora yazmayın:

- Wellner, P. (1993). DigitalDesk: masaya yansıtan ilk kamera-projektör çalışma alanlarından biri. *Communications of the ACM.*
- Ishii, H. ve Ullmer, B. (1997). Tangible Bits: fiziksel nesnelerle etkileşim (somut arayüzler). *CHI 1997.*
- Garrido-Jurado, S. ve diğerleri (2014). ArUco işaretlerinin tanıtıldığı makale. *Pattern Recognition.*
- Zhang, F. ve diğerleri (2020). MediaPipe Hands: gerçek zamanlı el takibi. *arXiv.*
- MEB, Türkiye Yüzyılı Maarif Modeli matematik dersi öğretim programı (öğrenme çıktıları için).
- Diskalkuli ve DEHB'de matematik müdahaleleri üzerine Türkçe tezler: [YÖK Ulusal Tez Merkezi](https://tez.yok.gov.tr) ve [DergiPark](https://dergipark.org.tr) üzerinde "diskalkuli", "özel öğrenme güçlüğü matematik", "artırılmış gerçeklik özel eğitim" aramaları.

## Yöntem

Yöntem, teknolojik tasarım sürecinin adımlarıyla anlatılır. Her adımda neyi neden seçtiğinizi yazın; jüri karar gerekçelerini sorar.

| Adım | Bu projede | Elinizdeki kanıt |
| --- | --- | --- |
| Problemi tanımla | Diskalkuli ve DEHB'de basamak, elde ve sıra takibi | Proje dokümanı, "Problem" bölümü |
| Araştır | Literatür ve mevcut ürünler | Giriş bölümü |
| Gereksinimleri belirle | Ekransız, düşük maliyetli, taşınabilir, 4 profil | Proje dokümanı |
| Seçenekleri üret ve seç | OCR / YOLO yerine ArUco; derinlik sensörü yerine IR kalem; avatar yerine TİD videosu | Proje dokümanı, "Kapsam dışı" tablosu |
| Prototip yap | Kol, kalem, yazılım | Kod deposu, STL dosyaları, fotoğraflar |
| Test et, yeniden tasarla | Teknik ölçümler ve pilot test | Bulgular tabloları |
| Paylaş | Rapor, sergi, video |  |

**Teknik ölçümler.** Rehber deneylerde ölçüm aracını ve tekrar sayısını istiyor. Her ölçümü aynı koşullarda en az 3 kez tekrarlayın ve ortalamayı raporlayın:

| Ölçüm | Nasıl | Tekrar |
| --- | --- | --- |
| Kart tanıma doğruluğu | 40 kartı farklı konum ve açılarda koy, kaçının doğru tanındığını say | 3 ışık koşulu × 3 tekrar |
| Projeksiyon sapması | Yansıyan çerçevenin kart kenarından uzaklığını cetvelle ölç (mm) | 9 konum × 3 |
| Kalibrasyon hatası | Yazılımın verdiği ortalama hata (piksel) | 5 kalibrasyon |
| Gecikme | Kalem dokunuşu ile ışığın belirmesi arasını telefonun ağır çekim videosuyla ölç | 20 dokunuş |
| Kalem algılama | 50 dokunuştan kaçı algılandı, kaç yanlış algılama oldu | 3 ışık koşulu |

**Pilot test ve izinler.** Bu bölüm başvurunun geçerliliğini doğrudan etkiler:

- Hedef grup MEB paydaşlarıysa (öğrenci, veli, öğretmen), **MEB Araştırma Uygulama İzin Belgesi** PDF olarak yüklenmelidir.
- Ankete, görüşmeye veya odak grubuna katılan herkes gönüllü katılım formu imzalar; 18 yaşı altındaki katılımcılar için imzalı **veli onam formu** gerekir.
- Raporda onam alındığı belirtilir ve formlar saklanır.
- Hangi izinlerin gerektiğini belirlemek öğrencilerin sorumluluğundadır.

MEB izni zaman alabilir. Öğretmenlerle yapılan çalışma da aynı izni gerektirir. Başvuruya kadar izin çıkmazsa pilot testi "Öneriler" bölümüne taşıyın ve Tablo 3'ü ekibin görev çalışma testiyle doldurun.

## İş-zaman çizelgesi

Rehber, ilk haftadan başlayan ve haftalık veya aylık hedefler içeren bir tablo istiyor. Başlangıç tarihi kesinleşince "Tarih" sütununu doldurun.

| Hafta | Tarih | İş | Durum (7 Aralık) |
| --- | --- | --- | --- |
| 1 |  | Literatür taraması, kol montajı, kamera-projektör kalibrasyonu, MEB izin başvurusu | Yazılım hazır; montaj ve izin bekliyor |
| 2 |  | Kart tanıma, IR kalem ve parmak takibi | Yazılım hazır; kalem yapımı bekliyor |
| 3 |  | Görev motoru ve üç görev |  |
| 4 |  | Dört profil, azalan destek, oturum kaydı, TİD klipleri |  |
| 5 |  | Teknik ölçümler, öğretmen gözlemli pilot test |  |
| 6 |  | Bulguların analizi, rapor yazımı, tanıtım videosu |  |

## Bulgular, sonuç ve öneriler

### Bulgular

Rehbere göre bu bölümde yorum olmaz; yalnızca sonuçlar, numaralı ve başlıklı tablo ve şekillerle verilir. Testlerden sonra doldurulacak tablolar:

**Tablo 1.** Kart tanıma doğruluğu

| Işık koşulu | Tekrar 1 (%) | Tekrar 2 (%) | Tekrar 3 (%) | Ortalama (%) |
| --- | --- | --- | --- | --- |
| Loş |  |  |  |  |
| Normal sınıf |  |  |  |  |
| Gün ışığı |  |  |  |  |

**Tablo 2.** Teknik ölçümler

| Ölçüm | Hedef | Ölçülen ortalama | Hedefe ulaştı mı? |
| --- | --- | --- | --- |
| Projeksiyon sapması (mm) | ≤ 5 |  |  |
| Kalibrasyon hatası (piksel) | ≤ 3 |  |  |
| Gecikme (ms) | ≤ 200 |  |  |
| Kalem algılama (%) | ≥ 95 |  |  |

**Tablo 3.** Pilot test gözlemleri (öğretmen gözlem formundan)

| Görev | Profil | Gözlemci | Başlangıç ipucu düzeyi | Bitiş ipucu düzeyi | Gözlem notu |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

Şekil önerileri: kurulu sistemin fotoğrafı, masaya yansıyan bir görevin fotoğrafı, oturum boyunca ipucu düzeyinin düşüşünü gösteren grafik (oturum kayıtlarından).

### Sonuç ve Tartışma

Bulguları amaçtaki alt hedeflerle tek tek karşılaştırın, literatürle ilişkilendirin ve sonuçları etkileyen etkenleri (ışık, el gölgesi, kamera kalitesi) yazın. Ulaşılamayan bir hedef de dürüstçe raporlanır ve nedeni tartışılır.

### Öneriler

Proje dokümanındaki "Kapsam dışı ve gelecek çalışma" tablosu buranın ham maddesidir: el yazısı tanıma, tam görme engeli için sesli ve kabartmalı sürüm, kalan iki modül, lise kademesi için görevler ve (yapılamadıysa) öğrencilerle pilot test.

## Kaynaklar, ekler ve teslim öncesi kontrol

**Kaynaklar** APA biçiminde, metinde atıf yapılan tüm kaynaklarla verilir. Yazılım kütüphaneleri (OpenCV, MediaPipe, manifold3d) de kaynak olarak anılabilir.

**Ekler:** uzun tablolar, ayrıntılı veriler, gözlem formu, izin belgeleri. Ek dosyalar PDF, adı en fazla 25 karakter, kişisel bilgi içermeyen ve her biri 10 MB'tan küçük olmalı. Kod deposunun bağlantısını da ekleyebilirsiniz.

**Teslim öncesi kontrol listesi**

- [ ] Ana alan seçildi ve danışmanla onaylandı
- [ ] Proje adı 15 kelimeyi aşmıyor
- [ ] Özet 150–250 kelime arasında, bulgular eklenerek güncellendi
- [ ] Rapor 20 sayfayı aşmıyor ve resmî şablona aktarıldı
- [ ] Tüm metin ekip tarafından kendi cümleleriyle yazıldı; yapay zekâ desteğinin beyanı danışmanla netleştirildi
- [ ] MEB izin belgesi, gönüllü katılım ve veli onam formları hazır (pilot test yapıldıysa)
- [ ] Her kaynak okundu ve APA biçiminde yazıldı
- [ ] Ek dosya adları kurallara uygun

Kaynak: [2204-A 2027 çağrı metni](https://tubitak.gov.tr/sites/default/files/2026-09/Ek-1b_2204_A_cagri_metni_2026-2027_17.08.2026_onaya_sunulan_v2.pdf), [2204-A 2027 lise proje rehberi](https://tubitak.gov.tr/sites/default/files/2026-09/lise_proje_rehberi_2027_onaya_sunulan.pdf), [TÜBİTAK Üretken Yapay Zekâ Rehberi](https://tubitak.gov.tr/sites/default/files/2025-09/UYZ_Rehberi-v02.pdf).
