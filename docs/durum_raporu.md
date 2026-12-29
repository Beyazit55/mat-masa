# Mat-Masa durum raporu

28 Aralık 2026

**En acil konu:** 2204-A başvurusu 4 Ocak 2027 saat 17.30'da kapanıyor; bir hafta var. Yazılım ve çıktılar hazır, ama sistem gerçek kamera ve basılı kartla hiç denenmedi. Yarışma, tamamlanmamış projeyi kabul etmiyor. Bu hafta yeni özellik eklemeyin; kâğıt sürümünü kurun, ölçün ve raporu yazın.

## Neredeyiz

| İş | Durum | Not |
| --- | --- | --- |
| Kart tanıma, sayı okuma | Yazılım hazır | Yalnız yapay görüntüyle denendi |
| Üç görev, azalan destek, oturum kaydı | Yazılım hazır | Python ve web sürümünde |
| Kâğıt sürümü | Yazılım ve çıktılar hazır | Basılacak, kesilecek, kurulacak |
| Dijital ikiz | Hazır | Benzetim, webcam ve Python ile canlı eşitleme |
| Teknik ölçüm | Araç hazır, veri yok | `olcum.py` ve kayıt formu |
| Erişilebilirlik profilleri | Yarım | Python: yüksek kontrast, odak ışığı, bekleterek seçim. Sesli yönerge yalnız web'de. TİD klibi yok |
| Projektör, kol, IR kalem | Yapılmadı | Kod ve STL dosyaları hazır; kâğıt sürümünde gerekmiyor |
| Pilot test | Yapılmadı | MEB izni gerekiyor |
| Yarışma raporu | İskelet var | Metni ekip yazacak |

## Eksikler

### Başvuruyu durdurabilecekler

1. **Gerçek ölçüm yok.** Elimizdeki bütün sayılar yapay görüntüden geliyor ve rapora bulgu olarak yazılamaz.
2. **Rapor yazılmadı.** 2–20 sayfa, tek PDF, özet 150–250 kelime. Başvuru TYBS üzerinden yapılıyor; öğrencilerin ve danışmanın ARBİS kaydı olmalı.
3. **Pilot test bu başvuruya yetişmez.** Hedef grubu öğrenci, veli veya öğretmen olan çalışmalar MEB araştırma izni istiyor; belge başvuru sırasında yükleniyor. Daha önce yedek plan olarak önerdiğim "yalnız öğretmenlerle test" de aynı izne giriyor; o öneri yanlıştı. Pilot testi "Öneriler" bölümüne yazın.
4. **Projenin iddiası değişti.** Kâğıt sürümünde ipucu ekranda görünüyor. Rapordan "ekransız", "projektör" ve "ışıkla yönlendirme" ifadelerini çıkarın ya da gelecek çalışma olarak yazın.
5. **Öğrenmeye etkisi bilinmiyor.** "Diskalkulide başarıyı artırır" denemez. Söylenebilecek olan: "destek amacıyla tasarlandı, teknik olarak şu doğrulukla çalışıyor."

### Jürinin soracağı eksikler

6. **Yapay zekâ desteği.** Kodun ve çizimlerin büyük bölümünü Claude yazdı. Bunu nasıl beyan edeceğinizi danışmanınızla bugün konuşun. Her ekip üyesi en az bir modülü kendi başına açıklayabilmeli ve değiştirebilmeli.
7. **Kaynak taraması yapılmadı.** Taslaktaki kaynaklar okunmadı. Türkçe diskalkuli çalışmaları da eklenmeli.
8. **Benzer projelerden farkınız yazılı değil.** Tablet uygulamalarından ve hazır kamera–kart sistemlerinden ne farkınız olduğunu bir paragrafla anlatın.

### Bekleyebilecekler

9. Python sürümünde ses ve TİD klipleri yok.
10. Projektör ve IR kalemle hiçbir deneme yok.
11. Oturum kayıtlarını grafiğe çeviren bir araç yok.

## Geliştirilebilecek ögeler

Bu başvuruya en çok katkı verecek olandan başlayarak:

| Öge | Neden değerli | Ne gerekiyor | Ne zaman |
| --- | --- | --- | --- |
| Tanıma oranını yükseklik ve ışığa göre ölçüp grafiğe dökmek | Tek sayı yerine ilişki gösterir | Yalnız ek ölçüm | Bu hafta, zaman kalırsa |
| İkizin tahminini gerçek ölçümle karşılaştırmak | "Dijital ikiz" sözünü sayıyla destekler | Aynı ölçümler | Bu hafta, zaman kalırsa |
| Python sürümüne sesli yönerge | Okuma güçlüğü olan öğrenci için ana kanal | Yazılım | Başvurudan sonra |
| Hata türü analizi (eldeyi unutma, basamak kaydırma) | Sistemi "doğru/yanlış" diyen araçlardan ayırır | Yazılım | Başvurudan sonra |
| Öğretmen özeti: oturum kaydından tek sayfalık PDF | Sınıfta kullanım gerekçesi | Yazılım | Başvurudan sonra |
| Eldeli çıkarma ve sayı doğrusu görevleri | İlk fikirde vardı | Yazılım ve yeni kartlar | Başvurudan sonra |
| Projektörle kalibrasyon | "Ekransız" iddiasını geri getirir | Projektör ve sağlam bir kol | Başvurudan sonra |
| Pilot test | Öğrenmeye etkisi ancak böyle görülür | MEB izni, öğretmen, onam formları | İzin çıkınca |

## 4 Ocak'a kadar plan

| Gün | Yapılacak | Gün sonunda elde olan |
| --- | --- | --- |
| 28 Aralık Pazartesi | Danışmanla konuşma, ARBİS ve TYBS girişleri, çıktıları alma | Herkesin girişi çalışıyor |
| 29 Aralık Salı | Kesme, yapıştırma, koliyi kurma, ilk deneme | Üç görev gerçek kamerayla açılıyor |
| 30 Aralık Çarşamba | Sorunları düzeltme, A bölümü ölçümleri | `olcum.csv` içinde 9 satır |
| 31 Aralık Perşembe | Kart okuma, görev ve gecikme testleri, fotoğraflar | Ölçüm formu dolu |
| 1 Ocak Cuma | Giriş ve yöntem bölümlerini yazma | İlk 6–8 sayfa |
| 2 Ocak Cumartesi | Bulgular, sonuç, öneriler, özet | Raporun tamamı |
| 3 Ocak Pazar | Danışman okuması, düzeltme, PDF | Yüklenecek dosya |
| 4 Ocak Pazartesi | Sabah başvuru ve onaylar | 17.30'dan önce onaylı başvuru |

**Karar noktası, 30 Aralık akşamı:** Görevler gerçek kamerayla çalışmıyor ve ölçüm alınamıyorsa başvuruyu danışmanınızla yeniden değerlendirin. Yarım projeyle başvurmak yerine pilot testi de içeren bir çalışmayla sonraki döneme hazırlanmak daha doğru olabilir.

## Neler denendi, neler denenmedi

- **Denendi:** Basılacak PDF'ler bilgisayarda görüntüye çevrildi, sanal olarak kesilip dizildi ve sahte kamera görüntüsü olarak programa verildi. Üç görev kartları doğru tanıdı; toplama ve kesir adımları doğru ilerledi. Ölçüm sayfasındaki 12 işaretin hepsi okundu.
- **Denenmedi:** Gerçek yazıcı, gerçek kâğıt, gerçek webcam, gerçek ışık. Koli standı da hiç kurulmadı.
- **Dijital ikizin söylediği:** 60° görüş açılı bir webcam'de 40 cm ve üstünde bütün kartlar okunuyor, 35 cm ve altında kenardakiler görüntüden çıkıyor. Çok loş ışıkta tanıma çöküyor. İkizin ışık modeli basittir; bunu bir tahmin sayın ve gerçek ölçümle sınayın.

Kaynak: [2204-A 2026–2027 çağrı metni](https://tubitak.gov.tr/sites/default/files/2026-09/Ek-1b_2204_A_cagri_metni_2026-2027_17.08.2026_onaya_sunulan_v2.pdf), [TÜBİTAK duyuruları](https://tubitak.gov.tr/tr/arama?page=980).
