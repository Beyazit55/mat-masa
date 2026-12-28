"""Kâğıt sürümü testleri: kesir seti, işaretçi, ölçüm hesabı, ikiz yayını.

Kamera gerekmez; basılı sayfanın işaretleri gerçek ölçüleriyle çizilip
perspektifle bozulur ve gerçek tanıma koduna verilir. Çalıştırma:
    python testler/test_kagit.py
"""
import json
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from algilama import IsaretBulucu  # noqa: E402
from ayarlar import (KESIR_ALTLIK, KESIR_ISARET_UZAKLIK_MM, KUCUK_ISARET_MM, OLCUM_ARALIK_MM, OLCUM_IDLERI,  # noqa: E402
                     SEKILLER, sozluk)
from gorev_motoru import Girdi, GorevMotoru  # noqa: E402
from gorevler import KesirBirlestirme  # noqa: E402
from ikiz_yayin import IkizYayini  # noqa: E402
from masa_durumu import MasaDurumu, isaretci_ucu  # noqa: E402
from olcum import kare_olc, ozetle  # noqa: E402

PMM = 2.2                      # piksel / mm: 50 cm'den 720p webcam'e yakın
MERKEZ = np.array([620., 270.])


def kare(isaretler, aci_kamera=True, gurultu=5):
    """isaretler: [(kimlik, x_mm, y_mm, aci)] ; (0, 0) = MERKEZ. Webcam benzeri kare döndürür."""
    im = np.full((720, 1280), 235, np.uint8)
    for kimlik, x, y, aci in isaretler:
        b = 8 * 40                                            # 1 birim beyaz kenarlıkla
        m = np.full((b, b), 235, np.uint8)
        m[40:280, 40:280] = cv2.aruco.generateImageMarker(sozluk(), kimlik, 240)
        olcek = KUCUK_ISARET_MM * PMM / 240
        c, s = olcek * np.cos(np.radians(aci)), olcek * np.sin(np.radians(aci))
        mx, my = MERKEZ + np.array([x, y]) * PMM
        M = np.float64([[c, -s, mx - c * b / 2 + s * b / 2], [s, c, my - s * b / 2 - c * b / 2]])
        cv2.warpAffine(m, M, (1280, 720), dst=im, flags=cv2.INTER_AREA, borderMode=cv2.BORDER_TRANSPARENT)
    if aci_kamera:
        H = cv2.getPerspectiveTransform(np.float32([[0, 0], [1280, 0], [1280, 720], [0, 720]]),
                                        np.float32([[12, 8], [1270, 0], [1262, 712], [4, 720]]))
        im = cv2.warpPerspective(im, H, (1280, 720), borderValue=235)
    im = cv2.GaussianBlur(im, (3, 3), 0).astype(float) * .85
    return np.clip(im + np.random.default_rng(3).normal(0, gurultu, im.shape), 0, 255).astype(np.uint8)


def yuva(aci, uzaklik=KESIR_ISARET_UZAKLIK_MM):
    return uzaklik * np.cos(np.radians(aci)), uzaklik * np.sin(np.radians(aci))


def test_kesir_kagit():
    motor, bulucu, masa = GorevMotoru([KesirBirlestirme()]), IsaretBulucu(), MasaDurumu()
    altlik = [(k, x, y, 0) for k, (x, y) in KESIR_ALTLIK.items()]
    t = [0.0]

    def oyna(parcalar, sure=1.0):
        im = kare(altlik + parcalar)
        for _ in range(int(sure * 20)):
            c = motor.guncelle(Girdi(masa.guncelle(bulucu.bul(im)), t[0]))
            t[0] += .05
        return c

    c = oyna([(70, -160, 0, 0), (71, 150, 0, 0)])
    assert motor.gorev.kagit and "kâğıt parçaları" in c.yonerge, c.yonerge
    c = oyna([(73, *yuva(0), 40)])
    assert "1/3" in c.yonerge and "yanlış" not in c.yonerge, c.yonerge
    c = oyna([(70, *yuva(0), 90)])
    assert len(motor.gorev.k_dolu) == 1, c.yonerge
    c = oyna([(70, *yuva(0), 90), (72, *yuva(135), 200), (71, *yuva(225), -45)])
    assert c.bitti and "= 1" in c.yonerge, c.yonerge
    c = oyna([(70, *yuva(0), 90), (72, *yuva(135), 200)])     # parça kaldırıldı
    assert not c.bitti and len(motor.gorev.k_dolu) == 2
    print("  kesir seti: 1/3 uymadı, üç parça bütünü tamamladı, kaldırılan parça fark edildi")


def test_isaretci():
    im = kare([(80, 30, 60, 25)], aci_kamera=False)
    uc = isaretci_ucu(MasaDurumu().guncelle(IsaretBulucu().bul(im)))
    gercek = MERKEZ + PMM * (np.array([30, 60]) + 90 * np.array([np.sin(np.radians(25)), -np.cos(np.radians(25))]))
    hata = np.hypot(*(uc - gercek)) / PMM
    assert hata < 3, hata
    print(f"  kâğıt işaretçi: uç hatası {hata:.1f} mm")


def test_olcum():
    ax, ay = OLCUM_ARALIK_MM
    sayfa = [(k, (i % 3 - 1) * ax, (i // 3) * ay - 50, 0) for i, k in enumerate(OLCUM_IDLERI)]
    b, sonuc = IsaretBulucu(), []
    for g in range(4, 9):
        sonuc.append(kare_olc(b.bul(kare(sayfa, gurultu=g))))
    o = ozetle(sonuc, [10.0] * 5)
    assert o["tanima_yuzde"] == 100 and o["hata_ort_mm"] < .5, o
    eksik = ozetle([kare_olc([])], [1.0])
    assert eksik["tanima_yuzde"] == 0 and eksik["hata_ort_mm"] == "", eksik
    print(f"  ölçüm: tanıma %{o['tanima_yuzde']}, konum hatası {o['hata_ort_mm']} mm (sentetik)")


def test_ikiz_yayini():
    y = IkizYayini(kapi=0)
    try:
        adres = f"http://127.0.0.1:{y.kapi}"
        assert json.load(urllib.request.urlopen(adres + "/durum"))["hazir"] is False
        motor, masa = GorevMotoru([KesirBirlestirme()]), MasaDurumu()
        n = masa.guncelle(IsaretBulucu().bul(kare([(70, 0, 0, 0)])))
        y.guncelle(n, motor.guncelle(Girdi(n, 0.0)), motor, None, 1280, 720)
        d = json.load(urllib.request.urlopen(adres + "/durum"))
        assert d["hazir"] and [k["kimlik"] for k in d["nesneler"]] == [70] and d["yonerge"], d
        assert b"ikiz.js" in urllib.request.urlopen(adres + "/ikiz/").read()
    finally:
        y.kapat()
    print("  ikiz yayını: durum ve sayfa yerel adresten okunuyor")


def test_a4e_sigiyor():
    for ad, cm in SEKILLER.values():
        g = max(p[0] for p in cm) - min(p[0] for p in cm)
        assert g <= 19, (ad, g)                              # A4 eni 21 cm, 1 cm kenar payı
    print("  şekil kartları A4 enine sığıyor")


if __name__ == "__main__":
    test_kesir_kagit()
    test_isaretci()
    test_olcum()
    test_ikiz_yayini()
    test_a4e_sigiyor()
    print("Tüm testler geçti.")
