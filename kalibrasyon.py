"""Katman 1: Kalibrasyon.

Projektör masaya 4 ArUco işareti yansıtır, kamera bunları görür ve
kamera pikselini projektör pikseline çeviren homografi matrisi hesaplanır.
Sonuç kalibrasyon.npz dosyasına yazılır. Kamera veya projektör yerinden
oynadığında yeniden çalıştırılmalıdır.

Kullanım:
    python kalibrasyon.py --ekran-x 1920 --kamera 0
"""
import argparse
import time

import cv2
import numpy as np

from algilama import IsaretBulucu, kamera_ac
from ayarlar import (
    KALIBRASYON_DOSYASI,
    KALIBRASYON_IDLERI,
    KAMERA_GENISLIK,
    KAMERA_YUKSEKLIK,
    PROJEKTOR_GENISLIK,
    PROJEKTOR_YUKSEKLIK,
    sozluk,
)

KARARLI_KARE = 15  # dört işaret art arda bu kadar karede görülmeli


def kalibrasyon_deseni(genislik=PROJEKTOR_GENISLIK, yukseklik=PROJEKTOR_YUKSEKLIK,
                       kenar=180, bosluk=60):
    """Beyaz zemin üzerinde dört köşede ArUco işareti olan görüntü.

    Döndürür: (görüntü, {kimlik: (4, 2) projektör köşeleri})
    """
    desen = np.full((yukseklik, genislik), 255, np.uint8)
    konumlar = [
        (bosluk, bosluk),
        (genislik - bosluk - kenar, bosluk),
        (genislik - bosluk - kenar, yukseklik - bosluk - kenar),
        (bosluk, yukseklik - bosluk - kenar),
    ]
    hedefler = {}
    for kimlik, (x, y) in zip(KALIBRASYON_IDLERI, konumlar):
        desen[y:y + kenar, x:x + kenar] = cv2.aruco.generateImageMarker(sozluk(), kimlik, kenar)
        # generateImageMarker 1 bitlik siyah kenarlığı karenin içine yerleştirir;
        # algılanan köşeler bu dış siyah karenin köşeleridir.
        hedefler[kimlik] = np.array(
            [(x, y), (x + kenar, y), (x + kenar, y + kenar), (x, y + kenar)], np.float32
        )
    return cv2.cvtColor(desen, cv2.COLOR_GRAY2BGR), hedefler


def homografi_hesapla(isaretler, hedefler):
    """Dört kalibrasyon işaretinin hepsi görülüyorsa (H, ortalama_hata_px) döndürür."""
    bulunan = {i.kimlik: i.koseler for i in isaretler if i.kimlik in hedefler}
    if len(bulunan) < len(hedefler):
        return None
    kamera = np.vstack([bulunan[k] for k in hedefler])
    projektor = np.vstack([hedefler[k] for k in hedefler])
    H, _ = cv2.findHomography(kamera, projektor, cv2.RANSAC, 3.0)
    if H is None:
        return None
    tahmin = cv2.perspectiveTransform(kamera.reshape(-1, 1, 2), H).reshape(-1, 2)
    hata = float(np.mean(np.linalg.norm(tahmin - projektor, axis=1)))
    return H, hata


def kalibrasyon_yukle(yol=KALIBRASYON_DOSYASI):
    try:
        veri = np.load(yol)
    except FileNotFoundError:
        raise SystemExit(
            f"{yol} bulunamadı. Önce kalibrasyon yapın: python kalibrasyon.py"
            "\nProjektör yoksa --onizleme ile çalıştırın."
        )
    return veri["H"]


def main():
    ap = argparse.ArgumentParser(description="Kamera-projektör kalibrasyonu")
    ap.add_argument("--kamera", type=int, default=0)
    ap.add_argument("--ekran-x", type=int, default=0,
                    help="Projektör ekranının yatay başlangıcı (ör. ana ekran 1920 genişse 1920)")
    args = ap.parse_args()

    desen, hedefler = kalibrasyon_deseni()
    kamera = kamera_ac(args.kamera, KAMERA_GENISLIK, KAMERA_YUKSEKLIK)
    bulucu = IsaretBulucu()

    cv2.namedWindow("desen", cv2.WINDOW_NORMAL)
    cv2.moveWindow("desen", args.ekran_x, 0)
    cv2.setWindowProperty("desen", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    cv2.imshow("desen", desen)
    cv2.waitKey(500)  # projektörün görüntüyü oturtması için

    print("Kamera dört köşe işaretini arıyor. İptal: q")
    art_arda, sonuc = 0, None
    while art_arda < KARARLI_KARE:
        tamam, kare = kamera.read()
        if not tamam:
            time.sleep(0.05)
            continue
        isaretler = bulucu.bul(kare)
        sonuc = homografi_hesapla(isaretler, hedefler)
        art_arda = art_arda + 1 if sonuc else 0

        hata_ayikla = kare.copy()
        for i in isaretler:
            cv2.polylines(hata_ayikla, [i.koseler.astype(np.int32)], True, (0, 255, 0), 2)
        bulunan = sum(1 for i in isaretler if i.kimlik in hedefler)
        cv2.putText(hata_ayikla, f"{bulunan}/4 isaret", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
        cv2.imshow("kamera", hata_ayikla)
        cv2.imshow("desen", desen)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            raise SystemExit("İptal edildi.")

    H, hata = sonuc
    np.savez(KALIBRASYON_DOSYASI, H=H, hata=hata,
             projektor=(PROJEKTOR_GENISLIK, PROJEKTOR_YUKSEKLIK))
    print(f"Kalibrasyon kaydedildi: {KALIBRASYON_DOSYASI} (ortalama hata {hata:.2f} px)")
    if hata > 3:
        print("Uyarı: hata 3 pikselden büyük. Kamera ve projektörün sabit olduğunu kontrol edin.")
    kamera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
