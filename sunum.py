"""Katman 5: Sunum. Masaya (projektöre) veya önizleme penceresine çizer.

OpenCV'nin kendi yazı tipi Türkçe karakterleri (ı, ş, ğ, İ) çizemez.
Türkçe metin için `yazi_tr` Pillow ile sistemdeki bir TrueType yazı tipini
kullanır; bulamazsa harfleri ASCII karşılıklarına çevirip OpenCV ile yazar.
"""
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from ayarlar import PROJEKTOR_GENISLIK, PROJEKTOR_YUKSEKLIK

SARI = (0, 230, 255)
YESIL = (80, 220, 80)
BEYAZ = (255, 255, 255)
TURUNCU = (0, 140, 255)
MERCAN = (89, 111, 255)
SOLUK = (150, 150, 150)
RENKLER = {"isik": SARI, "vurgu": MERCAN, "dogru": YESIL, "beyaz": BEYAZ, "soluk": SOLUK}

YAZI_TIPLERI = [
    "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
ASCII = str.maketrans("ıİşŞğĞüÜöÖçÇ", "iIsSgGuUoOcC")


@lru_cache(maxsize=16)
def _yazi_tipi(boyut):
    try:
        from PIL import ImageFont
    except ImportError:
        return None
    for yol in YAZI_TIPLERI:
        if Path(yol).exists():
            return ImageFont.truetype(yol, boyut)
    return None


def yazi_tr(tuval, metin, konum, renk=BEYAZ, boyut=28, ortala=True):
    """Türkçe karakterli metni yazar. konum: ortala=True ise metnin merkezi."""
    tip = _yazi_tipi(int(boyut))
    if tip is None:
        yazi(tuval, metin.translate(ASCII), konum, renk, boyut / 30, max(1, int(boyut / 14)), ortala)
        return
    from PIL import Image, ImageDraw
    kontur = max(2, int(boyut / 10))
    x0, y0, x1, y1 = tip.getbbox(metin, stroke_width=kontur)
    g, y = x1 - x0 + 4, y1 - y0 + 4
    x, yy = int(konum[0]), int(konum[1])
    if ortala:
        x, yy = x - g // 2, yy - y // 2
    # Yalnız metnin kapladığı küçük bölgeyi Pillow'a ver: hızlı kalır
    h, w = tuval.shape[:2]
    ax0, ay0, ax1, ay1 = max(x, 0), max(yy, 0), min(x + g, w), min(yy + y, h)
    if ax1 <= ax0 or ay1 <= ay0:
        return
    # Önce koyu kontur (açık zeminde de okunsun; projektörde ışık yok demektir), sonra metin
    bolge = tuval[ay0:ay1, ax0:ax1].astype(np.float32)
    for genislik, r in ((kontur, (0, 0, 0)), (0, renk)):
        maske = Image.new("L", (g, y), 0)
        ImageDraw.Draw(maske).text((2 - x0, 2 - y0), metin, font=tip, fill=255, stroke_width=genislik, stroke_fill=255)
        m = np.asarray(maske, np.float32)[ay0 - yy:ay1 - yy, ax0 - x:ax1 - x, None] / 255
        bolge = bolge * (1 - m) + np.array(r, np.float32) * m
    tuval[ay0:ay1, ax0:ax1] = bolge.astype(np.uint8)


def sahneyi_ciz(tuval, cizimler, kontrast=False):
    """gorev_motoru.Cizim listesini tuvale çizer."""
    if kontrast:
        tuval[:] = (tuval * 0.25).astype(np.uint8)
    for c in cizimler:
        renk = RENKLER.get(c.renk, SARI)
        if kontrast and c.renk == "isik":
            renk = (0, 255, 255)
        kal = c.kalinlik + (2 if kontrast else 0)
        if c.tur == "odak":
            x0, y0, x1, y1 = (int(v) for v in c.dikdortgen)
            karanlik = (tuval * 0.35).astype(np.uint8)
            maske = np.ones(tuval.shape[:2], bool)
            maske[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)] = False
            tuval[maske] = karanlik[maske]
        elif c.tur in ("cokgen", "cizgi"):
            p = np.array(c.noktalar, np.int32)
            if c.dolu:
                kat = tuval.copy()
                cv2.fillPoly(kat, [p], renk, cv2.LINE_AA)
                cv2.addWeighted(kat, c.alfa, tuval, 1 - c.alfa, 0, tuval)
            else:
                cv2.polylines(tuval, [p], c.tur == "cokgen", renk, kal, cv2.LINE_AA)
        elif c.tur == "daire":
            m = tuple(int(v) for v in c.merkez)
            if c.dolu:
                cv2.circle(tuval, m, int(c.r), renk, -1, cv2.LINE_AA)
            else:
                cv2.circle(tuval, m, int(c.r), renk, kal, cv2.LINE_AA)
        elif c.tur == "ok":
            (ax, ay), (kx, ky), (bx, by) = c.noktalar
            s = np.linspace(0, 1, 24)[:, None]
            egri = (1 - s) ** 2 * [ax, ay] + 2 * (1 - s) * s * [kx, ky] + s ** 2 * [bx, by]
            cv2.polylines(tuval, [egri.astype(np.int32)], False, renk, kal, cv2.LINE_AA)
            yon = egri[-1] - egri[-4]
            yon = yon / (np.linalg.norm(yon) + 1e-6) * 16
            dik = np.array([-yon[1], yon[0]]) * 0.6
            uc = np.array([egri[-1], egri[-1] - yon + dik, egri[-1] - yon - dik], np.int32)
            cv2.fillPoly(tuval, [uc], renk, cv2.LINE_AA)
        elif c.tur == "yazi":
            yazi_tr(tuval, c.metin, c.konum, renk, c.boyut)
        elif c.tur == "onay":
            x, y = c.merkez
            p = np.array([[x - 22, y], [x - 6, y + 16], [x + 24, y - 18]], np.int32)
            cv2.polylines(tuval, [p], False, YESIL, 8, cv2.LINE_AA)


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
