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
| 3 | Görev motoru ve üç görev | — |
| 4 | Erişilebilirlik profilleri, azalan destek | — |
| 5 | Ölçümler ve pilot test | — |
| 6 | Rapor ve sunum | — |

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

```
python kartlar_olustur.py
```

`kartlar/kartlar.pdf`: 40 kart, 4 sayfa (her rakamdan 4 kopya). Ölçeği **%100**
seçin, mat kâğıda basın. Aynı rakamın kopyaları farklı işaret taşır (köşedeki
#numara); böylece masada iki tane 8 olsa da sistem onları ayrı takip eder.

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

## Testler

Kamera gerektirmez:

```
python testler/test_sentetik.py   # kart tanıma, sayı okuma, kalibrasyon
python testler/test_hafta2.py     # kalem, bas/sürükle/bırak, bekletme
```

## Donanım

- **3D baskı parçaları:** [parcalar/](parcalar/README.md) — kol, cihaz tablası, IR kalem
- **IR kalem yapımı:** [docs/ir_kalem.md](docs/ir_kalem.md)
- **Malzeme listesi:** [docs/malzeme_listesi.csv](docs/malzeme_listesi.csv)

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
| `sunum.py` | 5 | Projektöre veya önizleme penceresine çizim |
| `hafta1_demo.py`, `hafta2_demo.py` | — | Haftalık teslim ölçütü demoları |
| `kartlar_olustur.py` | — | Basılacak kart PDF'i |

## Kart kimlikleri

| Kimlik | Anlamı |
| --- | --- |
| 0–39 | Rakam kartları: rakam = kimlik % 10 |
| 40–95 | Boş: onluk çubuğu, kesir parçası, geometrik blok için ayrıldı |
| 96–99 | Kalibrasyon işaretleri (yansıtılır, basılmaz) |

## Bilinen sınırlar

- Ekrandaki yazılar Türkçe karakter içermez (OpenCV yazı tipi kısıtı).
  Türkçe yazı ve ses, Pygame'e geçilince eklenecek.
- Kalem algılama, projektörün beyaz yansıttığı geniş alanlarda yanılabilir;
  büyük parlak alanlar boyut filtresiyle elenir.
