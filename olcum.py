"""Rapor için teknik ölçüm: tanıma oranı, konum hatası (mm), işlem süresi.

Ölçüm sayfasını (ciktilar/1_kesilecekler/07_olcum_sayfasi.pdf) düz bir zemine,
kameranın altına koyun. Sayfadaki 12 işaretin yeri kesin bilinir. Program köşe-
deki 4 işaretten kâğıt-kamera dönüşümünü hesaplar, kalan 8 işaretin bulunması
gereken yer ile bulunduğu yer arasındaki farkı milimetre olarak ölçer.

Kullanım (her ışık koşulunda 3 kez):
    python olcum.py --kosul los
    python olcum.py --kosul sinif
    python olcum.py --kosul gun_isigi

Sonuçlar olcumler/olcum.csv dosyasına eklenir. Bittiğinde rapor tabloları için:
    python olcum.py --ozet
"""
import argparse
import csv
import statistics
import time
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

from algilama import IsaretBulucu, kamera_ac
from ayarlar import KAMERA_GENISLIK, KAMERA_YUKSEKLIK, OLCUM_ARALIK_MM, OLCUM_IDLERI

DOSYA = Path("olcumler/olcum.csv")
ALANLAR = ["tarih", "kosul", "kare", "tanima_yuzde", "hata_ort_mm", "hata_en_buyuk_mm",
           "titreme_mm", "islem_ms", "mm_basina_piksel"]
KOSE_IDLERI = (OLCUM_IDLERI[0], OLCUM_IDLERI[2], OLCUM_IDLERI[9], OLCUM_IDLERI[11])


def gercek_konum(kimlik):
    """İşaret merkezinin sayfadaki yeri (mm), sol üst işarete göre."""
    i = kimlik - OLCUM_IDLERI[0]
    return np.array([(i % 3) * OLCUM_ARALIK_MM[0], (i // 3) * OLCUM_ARALIK_MM[1]])


def kare_olc(isaretler):
    """Bir karedeki sonuç: (bulunan sayısı, {kimlik: hata vektörü mm}, mm başına piksel)."""
    m = {i.kimlik: i.merkez for i in isaretler if i.kimlik in OLCUM_IDLERI}
    if not all(k in m for k in KOSE_IDLERI):
        return len(m), {}, None
    H, _ = cv2.findHomography(np.float32([m[k] for k in KOSE_IDLERI]),
                              np.float32([gercek_konum(k) for k in KOSE_IDLERI]))
    hata = {}
    for k, p in m.items():
        if k not in KOSE_IDLERI:
            q = cv2.perspectiveTransform(np.float32([[p]]), H).reshape(2)
            hata[k] = q - gercek_konum(k)
    olcek = np.linalg.norm(m[KOSE_IDLERI[1]] - m[KOSE_IDLERI[0]]) / (2 * OLCUM_ARALIK_MM[0])
    return len(m), hata, float(olcek)


def ozetle(kareler, sureler):
    """Tüm karelerden rapor değerlerini hesaplar."""
    bulunan = [n for n, _, _ in kareler]
    buyukluk = [float(np.hypot(*v)) for _, h, _ in kareler for v in h.values()]
    izler = defaultdict(list)
    for _, h, _ in kareler:
        for k, v in h.items():
            izler[k].append(v)
    titreme = [float(np.sqrt(np.var(np.array(v), axis=0).sum())) for v in izler.values() if len(v) > 1]
    olcekler = [o for _, _, o in kareler if o]
    yuvarla = lambda x, n: round(x, n) if x is not None else ""  # noqa: E731
    return {
        "kare": len(kareler),
        "tanima_yuzde": round(100 * sum(bulunan) / (len(kareler) * len(OLCUM_IDLERI)), 1),
        "hata_ort_mm": yuvarla(statistics.mean(buyukluk) if buyukluk else None, 2),
        "hata_en_buyuk_mm": yuvarla(max(buyukluk) if buyukluk else None, 2),
        "titreme_mm": yuvarla(statistics.mean(titreme) if titreme else None, 3),
        "islem_ms": round(statistics.mean(sureler), 1),
        "mm_basina_piksel": yuvarla(statistics.mean(olcekler) if olcekler else None, 2),
    }


def ozet_yaz():
    if not DOSYA.exists():
        raise SystemExit("Henüz ölçüm yok. Önce: python olcum.py --kosul sinif")
    gruplar = defaultdict(list)
    with open(DOSYA, encoding="utf-8-sig") as f:
        for s in csv.DictReader(f):
            gruplar[s["kosul"]].append(s)
    print("Tablo 1. İşaret tanıma oranı (%)")
    print(f"{'Koşul':12s} {'Tekrarlar':28s} Ortalama")
    for k, ss in gruplar.items():
        v = [float(s["tanima_yuzde"]) for s in ss]
        print(f"{k:12s} {'  '.join(f'{x:5.1f}' for x in v):28s} {statistics.mean(v):5.1f}")
    print("\nTablo 2. Teknik ölçümler (tekrarların ortalaması)")
    print(f"{'Koşul':12s} {'Konum hatası mm':>16s} {'En büyük mm':>12s} {'Titreme mm':>11s} {'İşlem ms':>9s}")
    for k, ss in gruplar.items():
        def ort(ad):
            v = [float(s[ad]) for s in ss if s[ad]]
            return f"{statistics.mean(v):.2f}" if v else "-"
        print(f"{k:12s} {ort('hata_ort_mm'):>16s} {ort('hata_en_buyuk_mm'):>12s} {ort('titreme_mm'):>11s} {ort('islem_ms'):>9s}")


def main():
    ap = argparse.ArgumentParser(description="Mat-Masa teknik ölçümü")
    ap.add_argument("--kosul", help="Işık koşulu: los, sinif, gun_isigi ...")
    ap.add_argument("--kamera", type=int, default=0)
    ap.add_argument("--kare", type=int, default=100, help="Ölçülecek kare sayısı")
    ap.add_argument("--ozet", action="store_true", help="Kayıtlı ölçümlerden tablo üret")
    args = ap.parse_args()
    if args.ozet:
        return ozet_yaz()
    if not args.kosul:
        ap.error("--kosul gerekli (ör. --kosul sinif)")

    kamera, bulucu = kamera_ac(args.kamera, KAMERA_GENISLIK, KAMERA_YUKSEKLIK), IsaretBulucu()
    print("Ölçüm sayfasını kameranın altına koyun. Boşluk: başlat · q: çıkış")
    kareler, sureler, basladi, bos = [], [], False, 0
    while len(kareler) < args.kare:
        tamam, kare = kamera.read()
        if not tamam:
            bos += 1
            if bos > 100:
                raise SystemExit("Kameradan görüntü alınamıyor.")
            time.sleep(0.02)
            continue
        bos, t0 = 0, time.perf_counter()
        isaretler = bulucu.bul(kare)
        sure = (time.perf_counter() - t0) * 1000
        sonuc = kare_olc(isaretler)
        if basladi:
            kareler.append(sonuc)
            sureler.append(sure)
        for i in isaretler:
            cv2.polylines(kare, [i.koseler.astype(np.int32)], True, (0, 200, 0), 2)
        durum = f"olculuyor {len(kareler)}/{args.kare}" if basladi else "hazir: bosluk tusu"
        cv2.putText(kare, f"{sonuc[0]}/12 isaret - {durum}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.imshow("olcum", kare)
        tus = cv2.waitKey(1) & 0xFF
        if tus == ord(" "):
            basladi = True
        if tus == ord("q"):
            raise SystemExit("Ölçüm iptal edildi; kayıt yapılmadı.")
    kamera.release()
    cv2.destroyAllWindows()

    satir = {"tarih": time.strftime("%Y-%m-%d %H:%M"), "kosul": args.kosul, **ozetle(kareler, sureler)}
    DOSYA.parent.mkdir(exist_ok=True)
    yeni = not DOSYA.exists()
    with open(DOSYA, "a", newline="", encoding="utf-8-sig" if yeni else "utf-8") as f:
        y = csv.DictWriter(f, ALANLAR)
        if yeni:
            y.writeheader()
        y.writerow(satir)
    for k, v in satir.items():
        print(f"  {k:18s} {v}")
    print(f"Kaydedildi: {DOSYA}")


if __name__ == "__main__":
    main()
