# IR kalem yapımı

Kalemin ucundaki LED yalnızca uç masaya bastırılınca yanar. Kamera LED'i
görünce "dokunuldu", göremeyince "kaldırıldı" anlar. Kalem USB'den beslenir;
pil gerekmez, kablo da kalemin kaybolmasını önler.

## Malzeme

| Parça | Not |
| --- | --- |
| 5 mm IR LED, 850 nm | 940 nm değil: webcam'ler 850 nm'yi daha iyi görür |
| 120 Ω direnç, 1/4 W | 5 V'tan yaklaşık 30 mA akım |
| 12x12 mm tact buton | 4 bacaklı; buton çıkıntısını kumpasla ölçün |
| Eski bir USB kablosu | Ucu kesilecek; USB-A erkek tarafı kalır |
| Isıyla daralan makaron, sıcak silikon | |
| 3D baskı: `kalem_govdesi`, `kalem_ucu`, `kalem_itici` | |

## Önce kameranızı test edin

Webcam'lerin çoğunda kızılötesini kesen bir filtre vardır. Kalemi yapmadan
önce bir TV kumandasını webcam'e doğru tutup tuşa basın ve
`python hafta1_demo.py --onizleme` görüntüsüne bakın:

- **Kumandanın ucu parlak görünüyorsa:** IR LED kullanın.
- **Görünmüyorsa:** IR LED yerine **parlak yeşil LED** ve **150 Ω** direnç
  kullanın, demoda `m` tuşuyla kalem modunu `renk` yapın. Devre aynıdır.

İki kameranız olduğu için ikisini de deneyin; IR'yi daha iyi gören kamerayı
seçin.

## Devre

```
USB kırmızı (+5V) ──[120 Ω]──[tact buton]──(+) LED uzun bacak
USB siyah  (GND)  ─────────────────────────(−) LED kısa bacak
USB beyaz/yeşil (veri): kullanılmaz, uçlarını ayrı ayrı makaronla kapatın
```

Butonun 4 bacağı ikişer ikişer birbirine bağlıdır. Ölçü aleti yoksa çapraz
iki bacağı kullanın; çapraz bacaklar her zaman butonun iki ayrı tarafıdır.

## Montaj

1. LED'in bacaklarını flanşın hemen arkasından 90° yana bükün, itici'nin ön
   yüzündeki kanala yatırın, sonra yan oluklardan arkaya doğru uzatın.
2. LED'i ön delikten dışarı çıkacak şekilde kalem ucuna, iticiyi de arkasından
   yerleştirin. LED flanşı dudağa takılmalı, itici rahat kaymalı.
3. Butonu arkadan yuvasına, basma yüzü uca bakacak şekilde koyun. LED
   bacaklarını butonun köşelerinden arkaya geçirin.
4. Butonu yerinde sıcak silikonla sabitleyin (yalnızca arka kenarlarından;
   butonun basma yüzüne silikon değmemeli).
5. USB kablosunu gövdenin arkasındaki delikten geçirin, devreyi lehimleyin,
   her eki makaronla yalıtın.
6. Kalem ucunun yakasını gövdeye bastırarak takın. Gevşekse bir tur bant sarın.

## Ayar

- Uca bastırınca buton "tık" etmeli. Etmiyorsa itici kısa kalmıştır:
  `parcalar/uret.py` içinde `BUTON_CIKINTI` değerini 0,5 azaltıp iticiyi
  yeniden basın. Uç bastırılmadan da LED yanıyorsa değeri artırın.
- Projektör beyaz yansıttığı yerde kalem ucu karışabilir. Demoda `d` tuşu
  kameranın kalemi nerede gördüğünü kırmızı halkayla gösterir.

## Güvenlik

850 nm ışık gözle görülmez ama LED'e çok yakından ve uzun süre bakmayın.
30 mA'lık tek bir 5 mm LED günlük kullanımda güvenlidir; daha güçlü IR
modülleri (1 W, 3 W) bu proje için gereksizdir ve kullanılmamalıdır.
