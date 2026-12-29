# Mat-Masa

Kamera ve mini projektörle sıradan bir masayı ışıkla yönlendiren bir matematik
çalışma yüzeyine çeviren sistem. Diskalkulisi veya DEHB'si olan öğrenciler
ekrana değil, önlerindeki kâğıda, sayı kartlarına ve bloklara bakar; sistem
bunları tanır ve ipuçlarını doğrudan üzerlerine yansıtır.

TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri Yarışması için
geliştirilmektedir.

## Durum

| Hafta | İş | Durum |
| --- | --- | --- |
| 1 | Kart tanıma, sayı okuma, kalibrasyon | Yazılım hazır, gerçek kamerayla test bekliyor |
| 2 | IR kalem, parmakla seçim | Yazılım hazır, kalem yapımı bekliyor |
| 3 | Görev motoru ve üç görev | Yazılım hazır, kamerayla test bekliyor |
| 4 | Erişilebilirlik profilleri, azalan destek | Azalan destek hazır; sesli yönerge yalnız web'de, TİD klipleri yok |
| 5 | Ölçümler ve pilot test | Ölçüm aracı hazır, veri yok; pilot test MEB iznine bağlı |
| 6 | Rapor ve sunum | İskelet hazır |

Ayrıntı, eksikler ve plan: [docs/durum_raporu.md](docs/durum_raporu.md)

## Kâğıt sürümü (3D baskı ve projektör yok)

**Yazdırılacak dosya: [ciktilar/BASKI_DOSYASI.pdf](ciktilar/BASKI_DOSYASI.pdf)** (5 sayfa, %100 ölçek).
Parçaların ayrı ayrı hâli [ciktilar/](ciktilar/README.md) klasöründedir. Kurulum:
[docs/kagit_surumu.md](docs/kagit_surumu.md).

```
python hafta3_demo.py --onizleme --girdi isaretci          # üç görev, kâğıt işaretçi
python hafta3_demo.py --onizleme --girdi isaretci --ikiz   # aynı anda dijital ikiz
python olcum.py --kosul sinif                              # rapor için ölçüm
python olcum.py --ozet                                     # tabloları yaz
```

## Dijital ikiz

`ikiz/index.html` masayı üç boyutlu gösterir. Sanal webcam'in görüntüsünü web
prototipindeki tanıma koduyla okur; yükseklik, eğim, görüş açısı ve ışığı
değiştirip hangi kurulumun çalışacağını denersiniz. Üç kaynağı vardır:

- **Simülasyon:** donanım gerekmez.
- **Kameradan canlı:** `ikiz/index.html` dosyasını Chrome ile açın (çift tıklayın),
  kamera iznini verin. Dizüstünün kendi kamerası yeter; basılı kâğıtlar kameraya görününce ikizde de belirir.
- **Python'dan canlı:** `--ikiz` seçeneğiyle açılan
  `http://localhost:8770/ikiz/?canli=python`. Yalnız bu bilgisayardan erişilir;
  kamera görüntüsü gönderilmez, yalnız kart konumları gider.

Işık ve gürültü basitleştirilmiş bir modeldir. İkizin sayıları rapora bulgu
olarak yazılmaz.

## Kurulum

Python 3.10 veya üstü gerekir.

```
pip install -r requirements.txt
```

Parmak takibi isteğe bağlıdır: `pip install mediapipe`. El modeli (8 MB) ilk
çalıştırmada `modeller/` klasörüne indirilir.

## Web prototipi

`web/index.html` tarayıcıda çalışan bir prototiptir: kamera, fotoğraf veya
sürüklenebilir sanal masa ile eldeli toplama görevini, ipucu düzeylerini,
erişilebilirlik profillerini (sesli yönerge dahil) ve oturum kaydını gösterir.
Kamera için sayfa bir sunucudan açılmalıdır:

```
python -m http.server 8000
```

ardından tarayıcıda `http://localhost:8000/web/`. Depo GitHub Pages'te
yayınlanırsa `https://<kullanıcı>.github.io/mat-masa/web/` adresinden de çalışır.

## Hızlı başlangıç: hiçbir donanım olmadan

```
python hafta2_demo.py --onizleme --girdi fare
```

Webcam açılır, sağda üç yuvarlak hedef görünür. Fareyi bir hedefin üzerinde
bekletin (parmak taklidi) veya sol tuşa basılı tutun (kalem taklidi).

## 1. Kartları bas

`ciktilar/BASKI_DOSYASI.pdf`: 5 sayfa. Ölçeği **%100** seçin, mat kâğıda basın.
Her rakamdan 3 kart vardır; aynı rakamın kopyaları farklı işaret taşır (köşedeki
#numara), böylece masada iki tane 8 olsa da sistem onları ayrı takip eder.

`kartlar/` klasöründeki büyük kartlar (40 mm işaret) projektörlü sürüm içindir.

## 2. Webcam ile deneme

Webcam'i beyaz bir kâğıdın üstüne tepeden bakacak şekilde sabitleyin.

```
python hafta1_demo.py --onizleme                 # kartlar ve sayı okuma
python hafta2_demo.py --onizleme --girdi parmak  # parmakla seçim
python hafta2_demo.py --onizleme --girdi kalem   # IR kalem
```

Birden çok kameranız varsa `--kamera 1` ile diğerini seçin. Çıkış: `q`.

## 3. Projektörle çalışma

1. Projektörü bilgisayara ikinci ekran olarak bağlayın ("genişlet" modu).
2. Ana ekranın genişliği (çoğunlukla 1920) `--ekran-x` olur.
3. `python kalibrasyon.py --ekran-x 1920`: projektör dört köşe işareti yansıtır,
   kamera dördünü görünce `kalibrasyon.npz` kaydedilir. Loş ortam kolaylaştırır.
4. `python hafta1_demo.py --ekran-x 1920` veya
   `python hafta2_demo.py --ekran-x 1920 --girdi kalem`

`d` tuşu kameranın ne gördüğünü ayrı pencerede gösterir. Kamera veya projektör
yerinden oynarsa kalibrasyonu tekrarlayın.

## 3. hafta: üç görev

```
python hafta3_demo.py --onizleme --girdi fare            # Görev 1 (rakam kartları)
python hafta3_demo.py --onizleme --girdi fare --gorev 2  # şekil kartı gerekir
python hafta3_demo.py --onizleme --girdi fare --gorev 3  # kart gerekmez
```

| Görev | Masada | Nasıl oynanır |
| --- | --- | --- |
| 1. Eldeli toplama | İki satır rakam kartı | Sonuç kartını ışıklı kutuya koy; sistem basamak basamak ilerler |
| 2. Çevre ve alan | Bir şekil kartı (`ciktilar/1_kesilecekler/04_sekil_kartlari.pdf`) | Kenarlar sırayla yanar; çevreyi, sonra alanı seçeneklerden seç |
| 3. Kesir | Hiçbir şey | Parçayı seç, uygun boşluğun üzerinde beklet; 1/3 hiçbir boşluğa uymaz |

Kesir altlığı kameraya görününce Görev 3 kendiliğinden kâğıt parçalarla oynanır.

Seçim, parmağı (veya fareyi) hedefin üzerinde bekleterek ya da kalemle
dokunarak yapılır. Tuşlar: `1` `2` `3` görev seç · `n` sonraki · `r` yeniden
başlat · `o` odak ışığı · `k` yüksek kontrast · `+` / `-` ipucu düzeyi.

Her oturum `oturumlar/` klasörüne CSV olarak yazılır: saat, görev, olay,
adım, ipucu düzeyi ve adım süresi. Süreç odaklı değerlendirme ve rapordaki
Tablo 3 bu kayıttan doldurulur.

**Azalan destek:** İlk denemede doğru yapılan 3 adımda ipucu düzeyi bir
azalır; aynı adımda 2 kez takılınca bir artar (`gorev_motoru.Destek`).

## Testler

Kamera gerektirmez:

```
python testler/test_sentetik.py   # kart tanıma, sayı okuma, kalibrasyon
python testler/test_hafta2.py     # kalem, bas/sürükle/bırak, bekletme
python testler/test_hafta3.py     # görev motoru, azalan destek, üç görev
python testler/test_kagit.py      # kesir seti, kâğıt işaretçi, ölçüm, ikiz yayını
```

## Donanım

- **3D baskı parçaları:** [parcalar/](parcalar/README.md) — kol, cihaz tablası, IR kalem
- **IR kalem yapımı:** [docs/ir_kalem.md](docs/ir_kalem.md)
- **Malzeme listesi:** [docs/malzeme_listesi.csv](docs/malzeme_listesi.csv)

## Dokümanlar

Proje dokümanı, TÜBİTAK 2204-A rapor taslağı, pilot test izin dosyası ve
TİD çekim listesi [docs/](docs/README.md) klasöründedir.

## Dosyalar

| Dosya | Katman | Görevi |
| --- | --- | --- |
| `ayarlar.py` | — | Tüm sabitler: kart kimlikleri, çözünürlük, takip ayarları |
| `kalibrasyon.py` | 1 | Kamera pikseli → projektör pikseli homografisi |
| `algilama.py` | 2 | ArUco işaretlerini bulur |
| `kalem.py` | 2 | IR kalem ucu, bas / sürükle / bırak olayları |
| `el_takibi.py` | 2 | İşaret parmağı ucu (MediaPipe) |
| `masa_durumu.py` | 3 | Titreşimsiz kart listesi, satırlara ayırma, sayı okuma |
| `bekletme.py` | 4 | Bekleterek seçim (temassız seçim profili) |
| `gorev_motoru.py` | 4 | Girdi/çıktı, azalan destek, oturum kaydı, görev geçişi |
| `gorevler/` | 4 | Eldeli toplama, çevre-alan, kesir |
| `sunum.py` | 5 | Projektöre veya önizleme penceresine çizim |
| `hafta1_demo.py` … `hafta3_demo.py` | — | Haftalık teslim ölçütü demoları |
| `kartlar_olustur.py` | — | Basılacak rakam ve şekil kartı PDF'leri |
| `olcum.py` | — | Rapor için tanıma oranı, konum hatası, işlem süresi |
| `ikiz_yayin.py` | — | Masa durumunu dijital ikize yayınlar |
| `ikiz/` | — | Dijital ikiz sayfası |
| `ciktilar/` | — | Basılacak her şey ve üretici betikler |

## Kart kimlikleri

| Kimlik | Anlamı |
| --- | --- |
| 0–39 | Rakam kartları: rakam = kimlik % 10 |
| 40–51 | Ölçüm sayfası |
| 60–62 | Şekil kartları: kare 10x10, dikdörtgen 12x6, dik üçgen 12-16-20 cm |
| 70–73 | Kesir parçaları: 1/2, 1/4, 1/4, 1/3 |
| 74–75 | Kesir altlığının yer işaretleri |
| 80 | Kâğıt işaretçi |
| 96–99 | Kalibrasyon işaretleri (yansıtılır, basılmaz) |

## Bilinen sınırlar

- Türkçe yazı, sistemdeki Arial veya DejaVu yazı tipiyle çizilir; ikisi de
  yoksa harfler ASCII karşılıklarına çevrilir. Sesli yönerge şimdilik yalnız
  web prototipinde var.
- Kalem algılama, projektörün beyaz yansıttığı geniş alanlarda yanılabilir;
  büyük parlak alanlar boyut filtresiyle elenir.
