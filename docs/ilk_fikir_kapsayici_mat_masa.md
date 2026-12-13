### Proje Konsepti: "Kapsayıcı Mat-Masa" (Çoklu Modaliteli Artırılmış Çalışma Alanı)

Projenin temel amacı; masanın üstüne yerleştirilen bir tepe kamerası (bilgisayarlı görü) ve bir pico/mini projeksiyon ile fiziksel çalışma masasını, kâğıtları ve manipülatifleri interaktif bir artırılmış gerçeklik yüzeyine çevirmektir. Sistem tek bir temel gövde üzerinde çalışır; farklı engel türlerine yönelik adaptasyonlar yazılımsal modlar ve tak-çıkar fiziksel eklentilerle sağlanır.

---

### Tüm Engel Gruplarını Kapsayan Modüler Mimari

| Engel Grubu | Karşılaşılan Temel Sorun | Sistem Tarafından Sunulan İnovatif Çözüm |
| --- | --- | --- |
| **Diskalkuli & DEHB** | Sayı algısı eksikliği, dikkatin dağılması, işlem sırasını kaybetme | **Işıklı Odak Tüneli:** Projeksiyon yalnızca işlem yapılan basamağı veya soruyu aydınlatır; diğer alanları karartır. Sayı doğrusu ve dinamik 10'luk çerçeve izdüşümüyle sayı hissi görselleştirilir. |
| **Görme Engeli & Az Gören** | Sembolleri görememe, kâğıttaki koordinatı kaybetme | **Yüksek Kontrast & Ses/Haptik Dönüt:** Az görenler için siyah zemin üzerine sarı/neon projeksiyon. Tam görme engeli için kabartma dokulu bloklar masaya konduğunda sistem bloğu tanır ve sesli yönlendirme yapar. |
| **İşitme Engeli** | Sesli yönergeleri ve öğretmen komutlarını alamama | **Görsel Alt Yazı & Animasyonlu El:** Masanın sol/sağ köşesine projeksiyonla Türk İşaret Dili (TİD) matematik terimleri avatarı veya adım adım görsel oklar yansıtılır. |
| **Fiziksel / İnce Motor Kısıtlılığı** | Kalem tutamama, kâğıdı sabitleyememe | **Temassız Jest & Geniş İşaretçi:** Kalem yerine masaya yerleştirilen iri, ergonomik geometrik takozlar veya el hareketleri (OpenCV el takibi) ile nesneleri "seçme ve sürükleme" imkânı. |

---

### Sistem Bileşenleri ve Donanım Mimarisi

* **Gövde & Stand:** Alüminyum sigma profil veya 3D baskı parçalardan oluşan, masaya mengeneyle sabitlenebilen "L" veya "T" tipi tepe askı kolu (yaklaşık 50–65 cm yükseklik).
* **Görüntüleme:**
* 1 adet geniş açılı USB Web Kamerası (1080p, 30 FPS).
* 1 adet mini LED projeksiyon (HDMI bağlantılı, en az 200–300 ANSI lümen).


* **İşlem Birimi:** Python ortamını çalıştırabilecek standart bir dizüstü bilgisayar, mini PC veya Raspberry Pi 5.
* **Ses & Titreşim:** Mini masa hoparlörü ve kaba motor kısıtlılığı olanlar için bileğe takılabilen Bluetooth/kablolu minik titreşimli onay pedi.

---

### 1.5 Aylık (6 Haftalık) İcraat Takvimi

* Hafta 1: Mekanik Tasarım ve Kalibrasyon
Tepe askı profilinin montajı ve 3D parçaların basılması. Projeksiyon ile kameranın masa yüzeyine homografi (perspektif eşleme) kalibrasyonunun OpenCV ile tamamlanması. Masada tıklanan/görülen noktanın projeksiyonda piksel piksel aynı yere denk gelmesi sağlanır.


* Hafta 2: Görüntü İşleme ve Takip Motoru
MediaPipe / OpenCV ile renkli işaretçi, el ucu veya özel işaretli (ArUco / AprilTag) fiziksel blokların tespiti. Öğrencinin masaya koyduğu nesnelerin koordinatlarının anlık üretilmesi.


* Hafta 3: Maarif Modeli Matematik Kazanım Arayüzü
Pygame veya Kivy üzerinde 3 ana modülün kodlanması: (1) Doğal Sayılarda Ritmik Sayma ve Sayı Doğrusu, (2) Basamak Değeri & Eldeli Toplama Yolu, (3) Kesirler ve Şekil Geometrisi.


* Hafta 4: Erişilebilirlik Eklentileri
Tüm modüllere 4 farklı erişilebilirlik profilinin eklenmesi (Yüksek Kontrast Modu, TİD İşaret Dili Destek Penceresi, Sesli Betimleme/Yönerge Modülü, DEHB Odak Işığı Modu).


* Hafta 5: Saha / Pilot Test ve Hata İyileştirme
Özel eğitim öğretmenleri veya rehberlik servisiyle birlikte test sürüşü. Işık parlaklığı, ses gecikmesi ve el takibi hassasiyetinin gerçek masa koşullarında ayarlanması.


* Hafta 6: Nihai Entegrasyon, Rapor ve Sunum
Sistem kablolamasının düzenlenmesi, modüler taşıma çantasına sığacak hale getirilmesi, Maarif Modeli kazanım eşleştirme tablosunun ve tanıtım videosunun hazırlanması.


---

### Hızlı Geliştirme İçin Teknik Kısayollar (Riskleri Sıfırlama)

1. **OCR / Ağır Yapay Zekâ Eğitimi Yapmayın:** Öğrencinin masaya elle yazdığı kötü yazıyı canlı okumaya çalışmak 1.5 ayı tüketir. Bunun yerine blokların/kartların altına **ArUco kodları** veya parlak renkli etiketler koyun; OpenCV tek satırda milisaniyeler içinde hatasız tanır.
2. **Kamera-Projeksiyon Eşlemesi (Homografi):** Projeksiyonun masaya yansıttığı 4 köşe noktasına kamerayla bakıp `cv2.findHomography` fonksiyonuyla dönüşüm matrisini alın. Bu sayede fiziksel masadaki herhangi bir nesnenin üstüne sıfır kaymayla grafik bindirilir.
3. **Müfredat Kapsamını 3 Somut Görevle Sınırlayın:** Yarışma veya sergi jürisi 50 tane yarım özellik yerine kusursuz çalışan 3 senaryoyu görmek ister:
* **Görev 1 (Diskalkuli/DEHB):** 2 basamaklı toplama işleminde eldenin kâğıt üzerinde ışık huzmesiyle komşu basamağa akması.
* **Görev 2 (Az Gören/İşitme):** 3D basılmış üçgen/kare blokların masaya konduğu anda kenarlarının neon ışıkla belirip çevresinin ve alan formülünün ekranda/masada işaret dili + sesle anlatılması.
* **Görev 3 (Fiziksel Engel):** Masaya dokunmadan parmak havada tutularak kesir parçalarının ışıkla birleştirilmesi.