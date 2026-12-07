"""Katman 5: Sunum. Masaya (projektöre) veya önizleme penceresine çizer.

Not: OpenCV'nin yazı tipi Türkçe karakterleri (ı, ş, ğ, ü, ö, ç, İ) çizemez.
Ekrana yazılan metinler şimdilik ASCII tutulur; Türkçe yazı ve ses için
ilerleyen haftalarda Pygame'e geçilecek.
"""
import cv2
import numpy as np

from ayarlar import PROJEKTOR_GENISLIK, PROJEKTOR_YUKSEKLIK

SARI = (0, 230, 255)
YESIL = (80, 220, 80)
BEYAZ = (255, 255, 255)
TURUNCU = (0, 140, 255)


class Sunum:
    """İki mod:
    - projektör: siyah tuval, tam ekran, projektörün bağlı olduğu ekranda.
    - önizleme: kamera görüntüsünün üstüne çizer (projektör yokken geliştirme).
    """

    def __init__(self, onizleme, ekran_x=0, pencere="Mat-Masa"):
        self.onizleme = onizleme
        self.pencere = pencere
        cv2.namedWindow(pencere, cv2.WINDOW_NORMAL)
        if not onizleme:
            # Projektör ikinci ekransa, ana ekranın genişliği kadar sağa kaydır.
            cv2.moveWindow(pencere, ekran_x, 0)
            cv2.setWindowProperty(pencere, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    def tuval(self, kamera_karesi):
        if self.onizleme:
            return kamera_karesi.copy()
        return np.zeros((PROJEKTOR_YUKSEKLIK, PROJEKTOR_GENISLIK, 3), np.uint8)

    def goster(self, tuval):
        """Tuvali gösterir, basılan tuşu döndürür (yoksa -1)."""
        cv2.imshow(self.pencere, tuval)
        return cv2.waitKey(1) & 0xFF


def cerceve(tuval, koseler, renk=SARI, kalinlik=4, pay=0.25):
    """Kartın çevresine, kenarından `pay` oranında dışarıda bir çerçeve çizer.

    Işık kartın üzerine değil çevresine düşer; böylece projeksiyon ArUco
    tespitini bozmaz.
    """
    merkez = koseler.mean(axis=0)
    genis = merkez + (koseler - merkez) * (1 + pay)
    cv2.polylines(tuval, [genis.astype(np.int32)], True, renk, kalinlik, cv2.LINE_AA)
    return genis


def yazi(tuval, metin, konum, renk=BEYAZ, olcek=1.0, kalinlik=2, ortala=True):
    (g, y), _ = cv2.getTextSize(metin, cv2.FONT_HERSHEY_SIMPLEX, olcek, kalinlik)
    x, yy = int(konum[0]), int(konum[1])
    if ortala:
        x -= g // 2
        yy += y // 2
    cv2.putText(tuval, metin, (x, yy), cv2.FONT_HERSHEY_SIMPLEX, olcek, renk, kalinlik, cv2.LINE_AA)
