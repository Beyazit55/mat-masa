# Kâğıt sürümü: kurulum ve kullanım

Kâğıt sürümünde 3D baskı, projektör ve lehim yoktur. Kartlar ve parçalar A4 kâğıda basılır, kamera bir kolinin üstüne konur, ipuçları dizüstü ekranında görünür. Yazılım projektörlü sürümle aynıdır.

## Hangi parça neyin yerine geçti

| Projektörlü sürüm | Kâğıt sürümü | Çıktı |
| --- | --- | --- |
| Sigma profil kol, 3D baskı bağlantılar | Ters çevrilmiş koli | 06_koli_kamera_standi |
| Mini projektör | Dizüstü ekranında canlı görüntü | – |
| IR kalem | İşaretli kâğıt işaretçi | 02_islem_altligi_ve_isaretci |
| Yansıtılan kesir parçaları | Kesilen kesir seti | 03_kesir_seti |
| Yansıtılan işlem çizgileri | Basılı işlem altlığı | 02_islem_altligi_ve_isaretci |

**Bunun bir bedeli var:** Projenin ana iddiası öğrencinin ekrana değil masaya bakmasıydı. Kâğıt sürümünde eller masada, ipucu ekrandadır. Raporda "ekransız" demeyin; projektörü "Öneriler" bölümüne yazın.

## Malzeme

| Malzeme | Miktar | Not |
| --- | --- | --- |
| Mat A4 kâğıt | 5 yaprak, yedekle 10 | Parlak kâğıt ışığı yansıtır, işaret okunmaz |
| Mukavva veya 160 g karton | 5 A4 | Kartların arkasına yapıştırılır, kıvrılmayı önler |
| Koli | 1 adet, en az 45 × 35 × 50 cm | Yükseklik kamera yüksekliğini belirler |
| Yapıştırıcı (stick), bant | 1'er | Kâğıdı dalgalandırmasın diye sıvı yapıştırıcı kullanmayın |
| Makas, maket bıçağı, metal cetvel | 1'er | Koliyi bir yetişkinle birlikte kesin |
| USB webcam ve dizüstü | Var | |
| Masa lambası | 1 | Kameranın yanından, eğik açıyla |

## Kurulum

1. `ciktilar/BASKI_DOSYASI.pdf` dosyasını (5 sayfa) **%100 ölçekle** ("Gerçek boyut") basın. "Sayfaya sığdır" kapalı olsun.
2. Sayfadaki 5 cm çizgisini cetvelle ölçün. 5 cm değilse ölçek yanlıştır; kesmeden önce yeniden basın.
3. Kartları mukavvaya yapıştırıp kesik çizgilerden kesin. Siyah karenin çevresindeki beyaz boşluğu kesmeyin; kamera işareti o boşluk sayesinde bulur.
4. Koliyi 06 numaralı sayfaya göre hazırlayın ve webcam'i deliğe oturtun. Mercek masadan yaklaşık 50 cm yukarıda olsun.
5. Altlığı ortaya koyun ve dört köşesinden bantlayın.

## Çalıştırma

```
pip install -r requirements.txt
python hafta3_demo.py --onizleme --girdi isaretci
python hafta3_demo.py --onizleme --girdi isaretci --ikiz
```

İkinci satır görevleri açar, üçüncüsü aynı anda dijital ikizi de canlı günceller. Yanlış kamera açılırsa `--kamera 1` ekleyin. Görevler `1`, `2`, `3` tuşlarıyla değişir, `q` çıkar.

| Görev | Masaya ne konur | Ne yapılır |
| --- | --- | --- |
| 1. Eldeli toplama | İşlem altlığı ve rakam kartları | İki sayıyı dizin, sonucun kartını soru işaretli kutuya koyun |
| 2. Çevre ve alan | Bir şekil kartı | Kâğıt işaretçinin ucunu doğru seçeneğin üstünde bekletin |
| 3. Kesir | Kesir altlığı ve parçalar | Parçaları dairenin içine yerleştirin; 1/3 hiçbir boşluğa uymaz |

## En kolay yol: kâğıtları dijital ikizde göstermek

Python, koli, webcam ve 3D baskı gerekmez; basılı kâğıt ve bilgisayarın kendi kamerası yeter.

1. GitHub'da **Code → Download ZIP** ile projeyi indirin ve klasöre çıkarın.
2. `ikiz/index.html` dosyasını Chrome ile açın.
3. **Kameradan canlı** sekmesinde **Kamerayı aç** düğmesine basın ve izin verin.
4. Kâğıdı kameraya yüzü dönük, 40–55 cm uzakta ve düz tutun. Parmağınız siyah karelerin üstüne gelmesin. Kart, şekil, kesir seti, işaretçi ve ölçüm sayfası ikizde aynı yerde belirir.

**Telefonla:** İkizin Claude bağlantısını telefonun tarayıcısında, hesabın sahibi olarak açın. **Kameradan canlı** sekmesinde **Kamerayı aç** arka kamerayı kullanır. Kamera açılmazsa (Claude uygulamasında açılmaz) **Fotoğraf çek veya seç** düğmesiyle masadaki kartların tepeden fotoğrafını okutun.

Birden çok kartla çalışırken işlem altlığını mukavvaya yapıştırıp kameranın karşısına dik dayayın; kartları hamur yapıştırıcı veya katlanmış bantla üstüne tutturun. Böylece elleriniz boş kalır ve kartları yer değiştirebilirsiniz.

İşlem altlığının üstünde işaret yoktur; ikizde altlık değil, üstüne koyduğunuz kartlar görünür. Görevleri ipucu düzeyleriyle oynamak için aynı yolla `web/index.html` dosyasını açın.

## Ölçüm (rapor için)

1. Ölçüm sayfasını (05) düz bir yüzeye bantlayın.
2. Her ışık koşulunda üç kez çalıştırın. Her seferinde sayfayı kaldırıp yeniden koyun; yoksa üç tekrar aynı ölçümün kopyası olur.

```
python olcum.py --kosul los
python olcum.py --kosul sinif
python olcum.py --kosul gun_isigi
python olcum.py --ozet
```

3. Son komut raporun tablolarını yazar. Kamera modelini, yüksekliği ve ışığı `ciktilar/2_formlar/01_olcum_kayit_formu.pdf` formuna işleyin.

## Sorun çıkarsa

| Belirti | Olası neden | Çözüm |
| --- | --- | --- |
| Hiçbir kart tanınmıyor | Beyaz kenar boşluğu kesilmiş veya görüntü bulanık | Yeni kart basın; merceği netleyin |
| Bazı kartlar gidip geliyor | Işık az, kart kıvrık veya parlama var | Lambayı yana alın, kartı mukavvaya yapıştırın |
| Altlığın kenarı görünmüyor | Kamera alçak | Dijital ikizde "Bu ayarlarla dene" ile uygun yüksekliği bulun, koliyi kitapla yükseltin |
| İşaretçi seçmiyor | Uç hedefin dışında veya işareti el kapatıyor | Sapın alt ucundan tutun, ucu hedefte bekletin |
| Yanlış kamera açılıyor | Birden çok kamera var | `--kamera 1` veya `--kamera 2` |
