# Çıktılar

Kâğıt sürümü için basılacak her şey burada. Sayfaların tamamı A4'tür.

**Basmadan önce:** Ölçek **%100** ("Gerçek boyut") olsun, "Sayfaya sığdır" kapalı olsun. Bir sayfa basıp 5 cm çizgisini cetvelle ölçün. Tek yüze, mat kâğıda, siyah beyaz basmak yeterlidir.

## Yalnız bunu basın: BASKI_DOSYASI.pdf

Bilgisayarın kendi kamerasıyla kullanım için gereken her şey, 16 sayfa. İlk sayfası yazdırma ayarlarını ve ne kesileceğini anlatır. Kısa deneme için 1–6. sayfalar yeter.

`HEPSI_TEK_DOSYA.pdf` koli standını ve izin formlarını da içerir; şimdi gerekmez.

## 1_kesilecekler: masa için

| Dosya | Sayfa | İçerik | Daha önce var mıydı? |
| --- | --- | --- | --- |
| 01_rakam_kartlari | 4 | 40 rakam kartı | Vardı (`kartlar/kartlar.pdf`), kesim çizgileri eklendi |
| 02_sekil_kartlari | 3 | Kare, dikdörtgen, dik üçgen | Vardı (`kartlar/sekiller.pdf`), üçgenin kâğıttan taşan ucu düzeltildi |
| 03_kesir_seti | 3 | Daire altlığı ve parçalar | Yeni |
| 04_islem_altligi | 1 | Yüzler, onlar, birler | Yeni |
| 05_kagit_isaretci | 1 | IR kalemin yerine | Yeni |
| 06_koli_kamera_standi | 2 | Delik şablonu ve yapılış | Yeni; 3D baskı kolun yerine |
| 07_olcum_sayfasi | 1 | `olcum.py` için | Yeni |

06 yalnız ayrı webcam'i tepeye sabitlemek içindir; bilgisayar kamerasıyla gerekmez.

## 2_formlar

| Dosya | Ne zaman |
| --- | --- |
| 01_olcum_kayit_formu | Bu hafta, teknik ölçümde |
| 02_ogretmen_gozlem_formu | MEB izni çıkınca |
| 03_veli_onam_formu | MEB izni çıkınca; metin projektörlü sürümü anlatır, önce MEB şablonuna aktarılır |
| 04_gonullu_katilim_formu | MEB izni çıkınca; aynı not geçerli |
| 05_tid_cekim_listesi | Klip çekiminde |

Formların metni önceden `docs/` içinde vardı, basılabilir hâlleri yeni. Ölçüm formu tümüyle yeni.

## 3_belgeler

Durum raporu, kurulum kılavuzu, proje dokümanı, rapor taslağı, izin dosyası ve IR kalem talimatı. Okumak içindir; hepsini basmanız gerekmez. IR kalem kâğıt sürümünde kullanılmaz.

## Yeniden üretmek

```
pip install reportlab pypdf markdown
python ciktilar/belge_uret.py
python ciktilar/uret.py
```

`belge_uret.py` Chrome veya Chromium ister.
