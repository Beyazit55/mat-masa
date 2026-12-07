# 3D baskı parçaları

![Önizleme](onizleme.png)

| Parça | Adet | Ne işe yarar |
| --- | --- | --- |
| `masa_tabani.stl` | 1 | Masaya işkenceyle sıkıştırılır; dikey profil yuvaya oturur |
| `kosebent.stl` | 2 | Dikey direği yatay kola bağlar (iki yandan) |
| `cihaz_tablasi.stl` | 1 | Kolun ucuna takılır; kamera ve projektör altına, aşağı bakacak şekilde vidalanır |
| `kalem_govdesi.stl` | 1 | IR kalemin gövdesi, USB kablosu arkadan çıkar |
| `kalem_ucu.stl` | 1 | LED, itici ve butonun oturduğu uç |
| `kalem_itici.stl` | 1 | Uca bastırılınca butona basan kayan parça |

Ölçüleri değiştirmek için `uret.py` dosyasının başındaki sabitleri düzenleyip
`python parcalar/uret.py` ile STL'leri yeniden üretin (`pip install manifold3d`).

## Baskı ayarları

| Ayar | Değer |
| --- | --- |
| Malzeme | PETG (önerilen; PLA da olur ama projektörün ısısında yumuşayabilir) |
| Katman | 0,2 mm |
| Duvar | 4 çevre (perimeter) |
| Doluluk | Taban, köşebent ve tabla için %40; kalem parçaları için %20 |
| Destek | Gerekmez, aşağıdaki yönlerde basılırsa |

Baskı yönleri: masa tabanı ve tabla düz yüzü aşağıda; köşebent uzun kolu
aşağıda; kalem ucu geniş yakası aşağıda (sivri ucu yukarıda); kalem gövdesi
kapalı ucu aşağıda; itici dik.

## İlk deneme baskısı

Geçme ölçüleri yazıcıdan yazıcıya değişir. Önce yalnızca **kalem ucu** ve
**itici**yi basın (20 dakika civarı): itici uçtaki deliğe rahat girip
çıkmalı, LED ön delikten geçmeli ama flanşı takılmalı. Sıkıysa `TOL`
değerini 0,1 artırıp yeniden üretin.

## Kol montajı

```
            [cihaz tablası]
   ┌──────────────────────────┐   ← kamera ve projektör altta, aşağı bakar
   └─────────────┬────────────┘
   yatay profil  │  (40 cm)
   ══════════════╪═════╗
                       ║ ← köşebentler
                       ║ dikey profil (60 cm)
                       ║
                  [masa tabanı] ← işkenceyle masaya
```

1. Dikey profili masa tabanının yuvasına oturtun. Yan deliklerden M5x10
   vidaları, profil kanalına önceden koyduğunuz T somunlara sıkın.
2. Yatay profili dikey profilin üst ucuna iki köşebentle bağlayın
   (her köşebentte 4 vida + T somun).
3. Cihaz tablasını yatay profilin ucuna, altına gelecek şekilde iki
   M5 vida + T somunla bağlayın.
4. Kamerayı ve projektörü tablanın yarıklarından 1/4" vidayla bağlayın.
   Yarıklar sayesinde ileri-geri kaydırarak ayar yapabilirsiniz.
5. Tabanı masanın kenarına işkenceyle sıkıştırın.

Projektör ağırlığı kolu esnetirse yatay profili kısaltın veya projektörü
dikey direğe yakın yarığa alın. Kamera veya projektörün yeri her değiştiğinde
kalibrasyonu yeniden yapın.
