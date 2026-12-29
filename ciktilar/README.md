# Çıktılar

Kâğıt sürümü için basılacak her şey burada. Sayfaların tamamı A4'tür.

**Basmadan önce:** Ölçek **%100** ("Gerçek boyut") olsun, "Sayfaya sığdır" kapalı olsun. Bir sayfa basıp 5 cm çizgisini cetvelle ölçün. Tek yüze, mat kâğıda, siyah beyaz basmak yeterlidir.

## Yalnız bunu basın: BASKI_DOSYASI.pdf

Bilgisayarın kendi kamerasıyla kullanım için gereken her şey, **5 sayfa**. Denemek için ilk 2 sayfa yeter: kartlar ve işlem altlığı.

`HEPSI_TEK_DOSYA.pdf` koli standını ve izin formlarını da içerir; şimdi gerekmez.

## 1_kesilecekler: masa için

| Dosya | Sayfa | İçerik |
| --- | --- | --- |
| 01_rakam_kartlari | 1 | 30 kart, her rakamdan 3 (39 × 45 mm) |
| 02_islem_altligi_ve_isaretci | 1 | Toplama altlığı ve IR kalemin yerine geçen işaretçi |
| 03_kesir_seti | 1 | Daire altlığı, 1/2, iki 1/4 ve 1/3 |
| 04_sekil_kartlari | 1 | Kare, dikdörtgen, dik üçgen (gerçek ölçüde) |
| 05_olcum_sayfasi | 1 | `olcum.py` için |
| 06_koli_kamera_standi | 2 | Ayrı webcam için delik şablonu ve yapılış |

**Eski, büyük baskıyla karıştırmayın.** 29 Aralık'ta parçalar küçültüldü ve yazılım yeni ölçülere göre ayarlandı. Eski kesir seti artık çalışmaz; eski rakam kartları okunur ama ikizde yanlış boyda görünür.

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
