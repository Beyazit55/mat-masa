"""Basılacak ArUco rakam kartlarını A4 sayfalar olarak üretir.

Her rakamdan 4 kopya, toplam 40 kart, sayfa başına 12 kart.
Çıktı: kartlar/kartlar.pdf (ve her sayfa için PNG).

Kullanım:
    python kartlar_olustur.py

Baskı: %100 ölçekte ("sayfaya sığdır" kapalı), mat kâğıda. Kartlar
kesim çizgilerinden kesilip mukavvaya yapıştırılabilir.
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from ayarlar import RAKAM_KOPYA_SAYISI, sozluk

DPI = 300
MM = DPI / 25.4
A4 = (int(210 * MM), int(297 * MM))
KART_MM = (60, 70)        # genişlik, yükseklik
ISARET_MM = 40            # ArUco kenarı
SUTUN, SATIR = 3, 4


def kart_ciz(kimlik, rakam):
    g, y = int(KART_MM[0] * MM), int(KART_MM[1] * MM)
    kart = np.full((y, g), 255, np.uint8)
    kenar = int(ISARET_MM * MM)
    isaret = cv2.aruco.generateImageMarker(sozluk(), kimlik, kenar)
    x0, y0 = (g - kenar) // 2, int(6 * MM)
    kart[y0:y0 + kenar, x0:x0 + kenar] = isaret
    # Çocuğun okuyacağı rakam, işaretin altında
    metin = str(rakam)
    olcek, kalinlik = 6.0, 14
    (tg, ty), _ = cv2.getTextSize(metin, cv2.FONT_HERSHEY_SIMPLEX, olcek, kalinlik)
    cv2.putText(kart, metin, ((g - tg) // 2, y - int(5 * MM)),
                cv2.FONT_HERSHEY_SIMPLEX, olcek, 0, kalinlik, cv2.LINE_AA)
    cv2.putText(kart, f"#{kimlik}", (int(2 * MM), y - int(2 * MM)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, 150, 2, cv2.LINE_AA)
    cv2.rectangle(kart, (0, 0), (g - 1, y - 1), 190, 2)  # kesim çizgisi
    return kart


def main():
    klasor = Path("kartlar")
    klasor.mkdir(exist_ok=True)
    kartlar = [(k * 10 + r, r) for r in range(10) for k in range(RAKAM_KOPYA_SAYISI)]
    kg, ky = int(KART_MM[0] * MM), int(KART_MM[1] * MM)
    sol = (A4[0] - SUTUN * kg) // 2
    ust = (A4[1] - SATIR * ky) // 2
    sayfa_basina = SUTUN * SATIR

    sayfalar = []
    for s in range(0, len(kartlar), sayfa_basina):
        sayfa = np.full((A4[1], A4[0]), 255, np.uint8)
        for j, (kimlik, rakam) in enumerate(kartlar[s:s + sayfa_basina]):
            x = sol + (j % SUTUN) * kg
            y = ust + (j // SUTUN) * ky
            sayfa[y:y + ky, x:x + kg] = kart_ciz(kimlik, rakam)
        no = len(sayfalar) + 1
        cv2.imwrite(str(klasor / f"sayfa_{no}.png"), sayfa)
        sayfalar.append(Image.fromarray(sayfa))

    pdf = klasor / "kartlar.pdf"
    sayfalar[0].save(pdf, save_all=True, append_images=sayfalar[1:], resolution=DPI)
    print(f"{len(kartlar)} kart, {len(sayfalar)} sayfa: {pdf}")
    sekil_kartlari(klasor)


def sekil_kartlari(klasor):
    """Görev 2'nin şekil kartları: her şekil bir A4 sayfada, gerçek boyutta.

    Şekli çizgisinden kesip kartona yapıştırın. Ortadaki işaret 4 cm olmalı;
    baskıdan sonra cetvelle kontrol edin.
    """
    from ayarlar import SEKIL_ISARET_CM, SEKILLER
    cm = 10 * MM
    sayfalar = []
    for kimlik, (ad, koseler) in SEKILLER.items():
        sayfa = np.full((A4[1], A4[0]), 255, np.uint8)
        # Şeklin sınır kutusunu sayfaya ortala: 16 cm'lik üçgen de A4'e sığsın
        orta = (np.min(koseler, axis=0) + np.max(koseler, axis=0)) / 2
        merkez = np.array([A4[0] / 2, A4[1] / 2 - 2 * cm]) - orta * cm
        noktalar = np.array([merkez + np.array(k) * cm for k in koseler], np.int32)
        cv2.polylines(sayfa, [noktalar], True, 0, 8, cv2.LINE_AA)
        kenar = int(SEKIL_ISARET_CM * cm)
        x0, y0 = int(merkez[0] - kenar / 2), int(merkez[1] - kenar / 2)
        sayfa[y0:y0 + kenar, x0:x0 + kenar] = cv2.aruco.generateImageMarker(sozluk(), kimlik, kenar)
        # Türkçe karakterleri OpenCV yazamadığı için başlık ASCII
        baslik = ad.translate(str.maketrans("ıİşŞğĞüÜöÖçÇ", "iIsSgGuUoOcC"))
        cv2.putText(sayfa, f"{baslik}  (#{kimlik})", (int(2 * cm), A4[1] - int(4 * cm)),
                    cv2.FONT_HERSHEY_SIMPLEX, 3, 0, 6, cv2.LINE_AA)
        cv2.putText(sayfa, "Kalin cizgiden kesin. Ortadaki isaret 4 cm olmali.",
                    (int(2 * cm), A4[1] - int(2.5 * cm)), cv2.FONT_HERSHEY_SIMPLEX, 1.6, 90, 3, cv2.LINE_AA)
        sayfalar.append(Image.fromarray(sayfa))
    pdf = klasor / "sekiller.pdf"
    sayfalar[0].save(pdf, save_all=True, append_images=sayfalar[1:], resolution=DPI)
    print(f"{len(sayfalar)} şekil kartı: {pdf}")


if __name__ == "__main__":
    main()
