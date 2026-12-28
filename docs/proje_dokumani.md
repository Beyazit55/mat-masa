# Mat-Masa: Akıllı Kalemli Artırılmış Matematik Çalışma Masası

Nov 10, 2026 · @Beyaz-Sama

## Özet

Mat-Masa, bir tepe kamerası ve mini projektörle sıradan bir okul masasını ışıkla yönlendiren bir matematik çalışma yüzeyine çevirir. Öğrenci ekrana değil, önündeki kâğıda, sayı kartlarına ve bloklara bakar; sistem bunları tanır ve ipuçlarını doğrudan üzerlerine yansıtır.

Bu doküman iki ön taslağı birleştirir: "Kapsayıcı Mat-Masa" (modüler gövde, erişilebilirlik profilleri, 6 haftalık plan) ve "Mat-Vizör & Akıllı Kalem" (kalem, azalan destek, hata yerine görsel yönlendirme).

Birleştirirken alınan dört karar:

- **Ana hedef kitle diskalkuli ve DEHB'dir.** Az gören, işitme engelli ve ince motor kısıtlılığı olan öğrenciler aynı gövde üzerinde çalışan erişilebilirlik profilleriyle desteklenir.
- **El yazısı tanıma (OCR) ve model eğitimi yoktur.** Rakamlar ve şekiller ArUco etiketli kart ve bloklarla girilir.
- **Dokunma, IR LED uçlu kalemle algılanır.** Tek kamerayla parmağın masaya değip değmediği güvenilir biçimde ayırt edilemez.
- **6 haftada 3 görev teslim edilir.** Beş modül yerine kusursuz çalışan üç senaryo hedeflenir.

## Problem ve hedef kitle

Diskalkulisi veya DEHB'si olan öğrenci çok basamaklı işlemde iki yerde takılır: sayının büyüklüğünü zihninde canlandıramaz ve işlem sırasını kaybeder. Tablet uygulamaları bunu ekrana taşıyarak çözer; bu ise kâğıt-kalem alışkanlığını ve fiziksel nesneyle çalışmayı devre dışı bırakır.

Mat-Masa desteği öğrencinin zaten çalıştığı yüzeye getirir. Ekran yoktur; ışık kâğıdın ve blokların üzerindedir.

| Grup | Projedeki yeri | Temel ihtiyaç |
| --- | --- | --- |
| Diskalkuli | Ana hedef | Sayı hissinin görselleştirilmesi, basamak ve elde mantığı |
| DEHB | Ana hedef | Tek adıma odaklanma, işlem sırasını kaybetmeme |
| Az gören | Profil | Yüksek kontrast, iri sembol, sesli yönerge |
| İşitme engelli | Profil | Sesli yönergenin görsel ve TİD karşılığı |
| İnce motor kısıtlılığı | Profil | Kalem tutmadan seçme ve sürükleme |

Tam görme engeli bu sürümün kapsamında değildir; gerekçesi "Kapsam dışı" bölümündedir. Hafif otizm spektrumu için ayrı bir profil tasarlanmamıştır; odak profili ve "yanlış" demeyen geri bildirim bu grupta da denenebilir.

## Sistem nasıl çalışır

Kamera masayı görür, yazılım masada ne olduğunu çözer, projektör ipucunu aynı noktaya yansıtır. Bu döngü saniyede yaklaşık 30 kez tekrarlanır.

&#91;embedded content: sistem döngüsü · 6 adım\]

Döngü masada başlar ve masada biter: öğrenci bir kartı oynattığında ışık bir sonraki karede onu izler.

**Girdi üç yoldan gelir:**

- **ArUco etiketli kart ve bloklar.** Her rakam kartı, onluk çubuğu, kesir parçası ve geometrik blok bir ArUco işareti taşır. OpenCV işaretin kimliğini, konumunu ve açısını verir; sistem masadaki sayıyı tahmin etmez, kesin olarak bilir.
- **IR kalem.** Ucuna bastırılınca yanan kızılötesi LED'li kalem. LED yalnızca temas anında yandığı için "dokundu mu, havada mı" sorusu donanımda çözülür. Kalem seçme, sürükleme ve onaylama için kullanılır; yazı yazmak için değil.
- **El takibi.** MediaPipe ile işaret parmağı ucu izlenir. Yalnızca kalem tutamayan öğrenciler için, parmağı bir hedefin üzerinde bekletme (dwell) yoluyla seçim yapar.

**Çıktı üç kanaldan verilir:** masaya yansıyan ışık (ana kanal), hoparlörden sesli yönerge ve bileğe takılan titreşimli onay pedi.

**Azalan destek.** Her görevin dört ipucu düzeyi vardır. Öğrenci art arda üç adımı ipucuna gerek kalmadan doğru yaptığında düzey bir kademe düşer; iki kez takıldığında bir kademe yükselir. Kural tabanlıdır, model eğitimi gerektirmez.

| Düzey | Masada görünen |
| --- | --- |
| 3 | Odak ışığı + hareketli animasyon + sesli yönerge |
| 2 | Odak ışığı + durağan ipucu (ok, çerçeve) |
| 1 | Yalnızca odak ışığı |
| 0 | Destek yok; yalnızca sonuç onayı |

**Hata geri bildirimi.** Sistem "yanlış" demez. Öğrenci bir adımı atladığında eksik parça o noktada canlandırılır: elde unutulduysa, on birliğin birleşip onlar basamağına akışı kâğıdın üzerinde gösterilir.

Kalibrasyon bir kez yapılır: projektör dört köşe işareti yansıtır, kamera bunları görür, `cv2.findHomography` kamera pikselini projektör pikseline çeviren matrisi üretir.

## Erişilebilirlik profilleri

Dört profil aynı üç görevin üzerinde çalışır; öğretmen oturum başında profili seçer, profiller birlikte de açılabilir.

| Profil | Kimin için | Ne değişir | Ek donanım |
| --- | --- | --- | --- |
| Odak ışığı | Diskalkuli, DEHB | Yalnızca işlem yapılan basamak aydınlanır, masanın kalanı kararır. Sayı doğrusu ve 10'luk çerçeve nesnelerin altına yansır. | Yok |
| Yüksek kontrast | Az gören | Siyah zemin üzerine sarı çizgi, kalın kenar, iri rakam. Her adım sesle de okunur. | Hoparlör |
| Görsel yönerge | İşitme engelli | Tüm sesli yönergeler masada yazı ve okla verilir. Masanın köşesinde önceden çekilmiş kısa TİD videosu oynar. | Yok |
| Temassız seçim | İnce motor kısıtlılığı | Kalem yerine iri ArUco'lu takoz veya parmak bekletme ile seçim. Hedefler büyür, bekleme süresi ayarlanır. | Titreşimli onay pedi |

TİD desteği animasyonlu avatar değil, video kliptir. Üç görevin yönergeleri için gereken klip sayısı sınırlıdır ve bir TİD bilen kişiyle bir günde çekilebilir.

## Donanım

Sistem tek gövdedir: masaya mengeneyle bağlanan bir kol, ucunda aşağı bakan kamera ve projektör. Tüm parçalar bir taşıma çantasına sığacak şekilde sökülür.

| Bileşen | Gereksinim | Not |
| --- | --- | --- |
| Askı kolu | Alüminyum sigma profil, 50–65 cm yükseklik, mengeneli | Bağlantı parçaları 3D baskı |
| Kamera | Geniş açılı USB, 1080p, 30 FPS | IR kalemi görebilmesi için IR filtresi zayıf veya sökülebilir olmalı |
| Projektör | Mini LED, HDMI, en az 200–300 ANSI lümen | Aydınlık sınıf için yetersiz kalabilir; "Riskler" bölümüne bakın |
| İşlem birimi | Dizüstü bilgisayar veya Raspberry Pi 5 | Geliştirme dizüstünde yapılır; Pi'ye geçiş 6. haftanın kararıdır |
| IR kalem | IR LED, uç anahtarı, düğme pil, 3D baskı gövde | Kalın, ergonomik tutuş |
| Kart ve bloklar | ArUco etiketli rakam kartları, onluk çubukları, kesir parçaları, üçgen/kare bloklar | Bloklar 3D baskı, etiketler mat kâğıda baskı |
| Ses | Mini masa hoparlörü |  |
| Onay pedi | Bileğe takılan titreşim motoru, kablolu veya Bluetooth | Yalnızca temassız seçim profilinde |
| Çalışma zemini | Mat beyaz altlık | Parlak masa yüzeyi projeksiyonu ve işaret tespitini bozar |

Bütçe bu dokümanda yoktur; bileşenler netleşince fiyat araştırmasıyla eklenecek.

## Yazılım mimarisi

Yazılım tek bir Python uygulamasıdır ve beş katmandan oluşur; her katman yalnızca bir üstündekine veri verir.

| Katman | Görevi | Araç |
| --- | --- | --- |
| 1. Kalibrasyon | Kamera pikselini projektör pikseline eşler; matrisi dosyaya kaydeder | OpenCV (`findHomography`) |
| 2. Algılama | ArUco işaretlerini, IR kalem ucunu ve parmak ucunu bulur | OpenCV ArUco modülü, parlaklık eşiği, MediaPipe Hands |
| 3. Masa durumu | Algılananları titreşimsiz, masa koordinatında bir nesne listesine çevirir ("3 kartı birler basamağında") | Düz Python |
| 4. Görev motoru | Görevin adımlarını, beklenen durumu, ipucu düzeyini ve profil ayarlarını yönetir | Durum makinesi, görev başına bir dosya |
| 5. Sunum | Işığı masaya çizer, sesi ve titreşimi tetikler | Pygame (tam ekran, projektöre) |

Üç tasarım kuralı:

- **Görev motoru kamerayı bilmez.** Yalnızca masa durumunu okur. Böylece görevler kamera olmadan, fareyle taklit edilen bir masa durumuyla geliştirilip test edilebilir.
- **Profil bir ayar dosyasıdır.** Renk paleti, yazı boyutu, ses açık/kapalı, bekleme süresi gibi değerleri tutar; görev kodu profile göre dallanmaz.
- **Kayıt tutulur.** Her oturumda adım, süre ve ipucu düzeyi bir dosyaya yazılır. Süreç odaklı değerlendirme için öğretmene verilecek özet bu kayıttan üretilir.

## Üç gösterim görevi

Proje bu üç senaryonun baştan sona kusursuz çalışmasıyla tamamlanmış sayılır.

### Görev 1: Eldeli toplama yolu

Profil: odak ışığı. Hedef: diskalkuli, DEHB.

1. Masaya basamak tablosu yansır; öğrenci iki sayıyı rakam kartlarıyla dizer (örnek: 47 + 38).
2. Yalnızca birler basamağı aydınlanır, kalan alan kararır. Kartların yanına 10'luk çerçevede 7 ve 8 nokta yansır.
3. Noktalar birleşir; on tanesi bir çubuğa dönüşür ve ışık huzmesi olarak onlar basamağına akar. Birlerde 5 kalır.
4. Öğrenci 5 kartını birler hanesine koyar; ışık onlar basamağına geçer.
5. Öğrenci onlar basamağını tamamlar; sonuç onaylanır.

İpucu düzeyi düştükçe 3. adımdaki animasyon önce durağan oka, sonra yalnızca odak ışığına iner.

### Görev 2: Şeklin çevresi ve alanı

Profil: yüksek kontrast + görsel yönerge. Hedef: az gören, işitme engelli.

1. Öğrenci üçgen veya kare bloğu masaya koyar.
2. Bloğun kenarları kalın sarı çizgiyle belirir; blok döndürülse de çizgi onu izler.
3. Kenarlar sırayla yanar, her birinin uzunluğu yanında yazar ve sesle okunur. Çevre, kenarların bir doğru üzerine açılmasıyla gösterilir.
4. Şeklin içi birim karelerle dolar; alan sayılır.
5. Aynı anda masanın köşesinde ilgili terimin TİD videosu oynar.

### Görev 3: Kesir birleştirme

Profil: temassız seçim. Hedef: ince motor kısıtlılığı.

1. Masaya bir bütün daire ve çevresinde kesir parçaları yansır (1/2, 1/4, 1/4).
2. Öğrenci parmağını bir parçanın üzerinde bekletir; parça seçilir, bilekteki ped titreşir.
3. Parmak hareket ettikçe parça onu izler; daireye yaklaşınca yerine oturur.
4. Parçalar tamamlandığında bütün yanar ve eşitlik masaya yazılır.

Aynı görev IR kalemle veya iri takozlarla da oynanabilir.

## Maarif Modeli ile pedagojik uyum

Proje, Türkiye Yüzyılı Maarif Modeli'nin üç ilkesine sistemin somut bir özelliğiyle karşılık verir.

| İlke | Sistemdeki karşılığı |
| --- | --- |
| Farklılaştırılmış öğretim | Aynı görev dört profille ve dört ipucu düzeyiyle sunulur; her öğrenci aynı kazanıma kendi yolundan ulaşır. |
| Süreç odaklı ölçme-değerlendirme | Sistem sonucu değil süreci kaydeder: hangi adımda ne kadar süre, hangi ipucu düzeyi, düzeyin oturumlar boyunca nasıl değiştiği. |
| Bütüncül gelişim | Ekran yerine kâğıt, kart ve blokla çalışmak el-göz koordinasyonunu destekler. "Yanlış" demeyen geri bildirim matematik kaygısını ve hata korkusunu azaltmayı hedefler. |

İskele kurma (scaffolding) projenin pedagojik çekirdeğidir: öğrenciye ihtiyacı kadar destek verilir ve destek, öğrenci ilerledikçe geri çekilir. Jüriye gösterilecek en güçlü kanıt, aynı öğrencinin oturumlar boyunca düşen ipucu düzeyidir.

Görevlerin İlkokul Matematik Dersi Öğretim Programı'ndaki öğrenme çıktılarıyla eşleştirmesi aşağıdaki tablodadır ([program](https://tymm.meb.gov.tr/upload/program/2024programmat1234Onayli.pdf)).

Proje 10. sınıf öğrencileri tarafından geliştirilir; kullanıcıları ilkokul öğrencileridir. Üç görevin karşılık geldiği öğrenme çıktıları 2–4. sınıflara dağılır. Programda eldeli toplama ayrı bir çıktı değildir; toplama çıktılarının öğrenme-öğretme uygulamaları içinde geçer.

| Görev | Sınıf | Öğrenme çıktısı |
| --- | --- | --- |
| 1. Eldeli toplama | 2 | MAT.2.2.1: toplama ve çıkarma ile günlük yaşam problemleri |
| 1. Eldeli toplama | 3 | MAT.3.1.2: 1000'e kadar olan sayıları çözümleyebilme (basamak değeri) · MAT.3.2.2: toplama ve çıkarma işlemlerini çözümleyebilme |
| 1. Eldeli toplama | 4 | MAT.4.2.2: en çok dört basamaklı sayılarla toplama ve çıkarma işlemlerini yapılandırabilme |
| 2. Çevre ve alan | 3 | MAT.3.3.4: şekillerin çevre uzunluğunu tahmin edebilme |
| 2. Çevre ve alan | 4 | MAT.4.3.3: geometrik şekillerin çevre uzunluğunu ölçmede araç ve teknolojiden yararlanabilme · MAT.4.3.4: standart olmayan ölçü birimleriyle alanı tahmin edebilme |
| 3. Kesir | 2 | MAT.2.1.7: bütün, yarım ve çeyrek arasındaki ilişki |
| 3. Kesir | 3 | MAT.3.1.9: bütün, yarım ve çeyreğin kesirle gösterimi · MAT.3.1.10: bütünü eş parçalara birim kesir olarak çözümleyebilme |
| 3. Kesir | 4 | MAT.4.1.8: birim kesirlerin büyüklük-küçüklük ilişkisi (1/3 çeldiricisi bu çıktıya bağlanabilir) |

**Programla uyuşmayan bir nokta:** 4. sınıfta alan, standart olmayan birimlerle tahmin olarak geçer; şimdiki Görev 2 ise alanı "cm²" olarak soruyor. İlkokul için "birim kare" diliyle sayma etkinliğine çevrilmeli; cm² ile alan hesabı ortaokul düzeyine aittir. Lise kademesi bu sürümün kapsamında değildir.

## 6 haftalık takvim

Her hafta tek bir teslim ölçütüyle biter; ölçüt karşılanmadan sonraki haftanın işine geçilmez.

| Hafta | İş | Teslim ölçütü |
| --- | --- | --- |
| 1 | Kolun montajı, 3D parçaların baskısı, kamera-projektör kalibrasyonu. Pilot test için okul ve veli izin sürecinin başlatılması. | Masaya konan bir ArUco kartının çevresine yansıtılan çerçeve kartla üst üste oturur. |
| 2 | Algılama katmanı: ArUco kartlar, IR kalem ucu, parmak ucu. Masa durumu katmanı. IR kalemin yapımı. | Masadaki tüm kartların kimliği ve konumu ile kalem dokunuşu ekranda canlı listelenir. |
| 3 | Görev motoru ve üç görevin temel akışı, ipucu düzeyleri olmadan. | Üç görev de baştan sona, tek profilde oynanır. |
| 4 | Dört profil, dört ipucu düzeyi, azalan destek kuralı, oturum kaydı. TİD kliplerinin çekimi. | Her görev en az hedef profiliyle çalışır; ipucu düzeyi kendiliğinden düşer ve yükselir. |
| 5 | Özel eğitim öğretmeni veya rehberlik servisiyle pilot test. Parlaklık, ses gecikmesi, bekleme süresi ayarları. | En az bir öğretmen gözlem formu doldurulmuş; bulunan hatalar listelenmiş ve kritik olanlar giderilmiş. |
| 6 | Kablolama, taşıma çantası, öğrenme çıktısı eşleştirme tablosu, rapor, tanıtım videosu. | Sistem çantadan çıkarılıp 10 dakikada kurulur ve üç görev kesintisiz gösterilir. |

Malzeme siparişi 1. haftadan önce verilmelidir; projektör ve IR LED'in gecikmesi tüm takvimi kaydırır.

**İlerleme (7 Aralık 2026):** 1. haftanın yazılım kısmı tamamlandı: ArUco rakam kartları (40 kart, her rakamdan 4 kopya), kalibrasyon, kart tanıma, satır satır sayı okuma ve projektörsüz önizleme modu. Kamerasız sentetik testte köşe hatası 0,6 px, kalibrasyon hatası 0,2 px. Kalan: kolun montajı ve projektörle gerçek kalibrasyon.

**İlerleme (7 Aralık 2026, akşam):** 2. haftanın yazılımı da tamamlandı: IR kalem takibi, parmak takibi, bekleterek seçim ve donanımsız fare modu. Kol ve IR kalem için 3D baskı parçaları, kalem yapım talimatı, [malzeme listesi](https://claude.ai/artifact/LXqvBHj4umAMJWoNkoZAFy) (alınacaklar yaklaşık 4.436 TL) ve [TÜBİTAK 2204-A rapor taslağı](https://claude.ai/artifact/JyQJyhAkQzUb9tFt3qPu8P) hazır. Ana alan önerisi: Teknolojik Tasarım.

**İlerleme (13 Aralık 2026):** 3. haftanın yazılımı tamamlandı. Görev motoru (azalan destek, CSV oturum kaydı) ve üç görev çalışıyor: eldeli toplama, çevre-alan, kesir. Görev 2 için şekil kartları (kare, dikdörtgen, 12-16-20 cm dik üçgen) basılmaya hazır. Ekrandaki Türkçe karakter sorunu giderildi. Ayrıca [web prototipi](https://claude.ai/artifact/E4dWVVFsJx6CGciUmrAqbW) ve [pilot test izin dosyası](https://claude.ai/artifact/RheYnNGpVushxP5Qjxoc2D) hazır. Kod: [Beyazit55/mat-masa](https://github.com/Beyazit55/mat-masa).

**İlerleme (28 Aralık 2026):** 3D baskı ve projektör gerektirmeyen kâğıt sürümü hazırlandı: rakam ve şekil kartları, kesir seti, işlem altlığı, kâğıt işaretçi, koliden kamera standı ve ölçüm sayfası. Dijital ikiz ve teknik ölçüm aracı eklendi. Yazılım hâlâ yalnız yapay görüntüyle denendi; sıradaki iş gerçek kamerayla kurulum ve ölçüm. 2204-A başvurusu 4 Ocak 2027 saat 17.30'da kapanıyor.

## Riskler ve önlemler

En büyük risk projektör parlaklığıdır; çünkü yazılımla düzeltilemez ve ancak 1. haftada, donanım elde olunca ölçülebilir.

| Risk | Etkisi | Önlem |
| --- | --- | --- |
| Projektör aydınlık sınıfta soluk kalır | Odak ışığı ve yüksek kontrast profili işlevini yitirir | 1. haftada gerçek sınıf ışığında deneme. Yetersizse masaya gölgelik veya daha parlak projektör. |
| El ve kol gölgesi projeksiyonu keser | İpucu öğrencinin elinin altında kalır | İpuçları nesnenin üstüne değil yanına veya üst kenarına yansıtılır; projektör öğrencinin karşısından eğimli bakar. |
| Projektör ışığı ArUco tespitini bozar | Kartlar tanınmaz veya titrer | Kartların üzerine ışık yansıtılmaz, çevresine yansıtılır; etiketler mat kâğıda basılır. |
| Kamera IR LED'i görmez | Kalem çalışmaz | Kamera seçilirken IR duyarlılığı denenir. Yedek plan: görünür renkli LED uç. |
| El takibi yansıyan ışık altında kararsız | Görev 3 güvenilmez olur | Bekleme süresi ve hedef boyutu büyütülür. Yedek plan: iri ArUco'lu takozla seçim. |
| Raspberry Pi 5 üzerinde kare hızı düşer | Gecikme, ışık nesnenin gerisinde kalır | Geliştirme ve gösterim dizüstüyle yapılır; Pi yalnızca yeterli hız ölçülürse kullanılır. |
| Pilot test izinleri gecikir | 5. hafta boşa geçer | İzin süreci 1. haftada başlar. İzin çıkmazsa test yapılmaz, "Öneriler" bölümüne yazılır; öğretmenlerle yapılan çalışma da aynı izne bağlıdır. |
| Kapsam genişler | Üç görev de yarım kalır | Yeni fikirler "Gelecek çalışma" listesine yazılır, takvime alınmaz. |

## Kapsam dışı ve gelecek çalışma

Aşağıdakiler iki ön taslakta yer alıyordu ama bu sürüme bilerek alınmadı.

| Konu | Neden alınmadı |
| --- | --- |
| El yazısı tanıma (OCR) | Çocuk el yazısını canlı ve güvenilir okumak 6 haftaya sığmaz. Kartlar aynı bilgiyi hatasız verir. |
| YOLOv8 ile nesne algılama | Veri toplama ve eğitim gerektirir. ArUco etiketleri eğitimsiz çalışır. |
| Tam görme engeli desteği | Projeksiyon tabanlı bir sistemin en zayıf olduğu gruptur; kabartma bloklar ve tümüyle sesli akış ayrı bir tasarım ister. |
| Animasyonlu TİD avatarı | Tek başına ayrı bir projedir. Yerine video klip kullanılır. |
| Dördüncü ve beşinci modül | İlk taslaktaki beş modülden üçü seçildi: toplama, geometri, kesir. Ritmik sayma ile sayı doğrusu ve eldeli çıkarma sonraya kaldı. |
| Derinlik (ToF) sensörü | Dokunma sorununu IR kalem daha ucuza çözer. |

OCR ve tam görme engeli desteği, çalışan bir ilk sürümün ardından en değerli iki genişleme adayıdır.

## Açık kararlar

Bu sorular yanıtlanmadan takvim başlatılamaz veya doküman tamamlanamaz.

- [ ] **Proje nereye sunulacak? → TÜBİTAK 2204.** Yarışma veya sergi, rapor biçimini ve son tarihi belirler.
- [ ] **Başlangıç tarihi nedir?** Takvim şu an hafta numarasıyla yazılı; tarihler buna göre eklenecek.
- [ ] **Ekipte kimler var ve kim neyi üstlenecek?** Mekanik, yazılım ve pedagojik içerik için sorumlu belirlenmeli.
- [ ] **Hangi sınıf düzeyi hedefleniyor? → Proje ekibi 10. sınıf; kullanıcılar tüm kademeler. Görevler kademeye göre dağıtıldı (aşağıdaki tablo).** Öğrenme çıktısı eşleştirme tablosu ve görevlerdeki sayı aralıkları buna bağlı.
- [ ] **Eldeki donanım nedir? → Webcam, USB kamera ve 3D yazıcı var; projektör, Raspberry Pi ve IR LED alınacak.** Projektör, kamera, 3D yazıcı ve Raspberry Pi'den hangileri mevcut, hangileri alınacak?
- [ ] **Bütçe sınırı var mı?** Projektör seçimini doğrudan etkiler.
- [ ] **Pilot test için hangi okul veya öğretmenle çalışılacak?** İzin süreci buna göre başlatılır.
- [ ] **TİD kliplerini kim çekecek?** TİD bilen bir kişi veya kurumla bağlantı gerekiyor.
