# Proje Fikri: "Mat-Vizör & Akıllı Kalem: Çoklu Modalite Tabanlı Arttırılmış Matematik Çalışma Masası"

Türkiye Yüzyılı Maarif Modeli'nin farklılaştırılmış öğretim, bütüncül gelişim ve süreç odaklı ölçme-değerlendirme felsefesine doğrudan entegre edilebilecek, yüksek inovasyon değerine sahip alternatif bir proje.

Bu sistem, özellikle diskalkuli (matematik öğrenme güçlüğü), dikkat eksikliği ve hiperaktivite bozukluğu (DEHB), hafif otizm spektrumu veya motor beceri kısıtlılığı yaşayan öğrencilere yöneliktir. Ekran bağımlılığı yaratmadan, öğrencinin masasında önündeki kâğıt veya fiziksel çalışma yüzeyi üzerinde yapay zekâ destekli etkileşimli bir öğrenme alanı oluşturur.

## 1. Çalışma Mimarisi ve İnovatif Mekanizma

**Tepeden Projeksiyon ve Bilgisayarlı Görü (Top-Down Computer Vision):**

- Masanın üstüne konumlandırılmış bir mikro kamera (veya derinlik/ToF sensörü) ile mini LED projektör yer alır.
- Masaya herhangi bir standart kâğıt, çalışma yaprağı veya düz beyaz zemin konur. Sistem masayı "etkileşimli bir akıllı yüzeye" çevirir.

**Akıllı İşaretçi / Kalem:**

- Öğrencinin elinde tuttuğu, ucu pasif renkli/IR ledli veya dokunmatik uçlu ergonomik bir aparat. Öğrenci yüzeye dokunduğunda kamera koordinatı algılar.

**Görsel ve Zamansal Somutlaştırma (Dynamic Scaffolding):**

- **Diskalkuli için Sayı Hissiyatı:** Öğrenci masaya "4" yazdığında veya 4 nesne koyduğunda, projektör nesnelerin altına dinamik ışık halkaları, sayı doğrusu yolları veya 10'luk çerçeve (ten-frame) izdüşümleri yansıtır.
- **İşlem Yolu Rehberliği:** Çok basamaklı toplama veya eldeli çıkarma işlemlerinde öğrencinin sıradaki adıma odaklanabilmesi için sadece işlem yapılan basamağı ışıkla vurgular (tünel görüş desteği — DEHB ve odak problemi için kritik).
- **Hata Analizli Yapay Zekâ Asistanı:** Öğrenci bir işlem adımı atlarsa sistem "Yanlış" demek yerine, eksik parçayı görsel animasyonla (örneğin eldenin onlar basamağına kaydığı bir ışık akışı) fiziksel kâğıdın üzerine yansıtır.

## 2. Maarif Modeli ile Pedagojik Uyum

- **Kademeli İskele Kurma (Scaffolding):** Maarif Modeli'nin beceri temelli yapısında yer alan "öğrenciye ihtiyacı kadar destek verme" ilkesine tam uyar. Öğrenci konuyu kavradıkça masadaki görsel ipuçları ve ışıklı rehberler dinamik olarak azalır.
- **Kaygı Azaltma ve Öz Düzenleme:** Matematik kaygısı yüksek olan özel gereksinimli bireylerde, hata yapma korkusunu "ışıkla yönlendirilen bir keşif oyununa" dönüştürür.
- **Doğal Çalışma Alışkanlığı:** Tablet ekranına dokunmak yerine kâğıt-kalem ve fiziksel nesnelerle çalışmayı teşvik ederek el-göz koordinasyonunu ve motor becerileri destekler.

## 3. İcraata Geçirme ve Prototipleme Adımları

**Donanım Katmanı:**

- Masanın üstüne yerleştirilecek hafif bir alüminyum/profil kol aparatı.
- Geniş açılı bir USB kamera veya Raspberry Pi Camera Modülü.
- Küçük bir mini pico LED projektör.

**Yazılım & Algoritma:**

- Görüntü İşleme: OpenCV tabanlı yüzey kalibrasyonu ve parmak/kalem ucu takibi.
- Model Entegrasyonu: Masadaki el yazısını veya manipülatifleri tanımak için hafif bir nesne algılama (YOLOv8 nano) ve OCR modeli.
- Arayüz/Projeksiyon: Python tabanlı (ör. Pygame/Kivy) bir projektör yansıtma arayüzü ile kâğıt üzerindeki koordinatlara tam oturan grafikler.

**Özel Eğitim Müfredatı:**

- Basamak kavramı, eldenin mantığı, kesirlerin modellenmesi ve geometrik şekillerin alan-çevre sınırlarının kâğıt üzerinde ışıkla canlandırıldığı 5 temel modül hazırlanması.
