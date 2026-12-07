"""Kamera olmadan çalışan testler.

Bilinen bir perspektifle bozulmuş sentetik "kamera görüntüsü" üretir ve
algılama, masa durumu, sayı okuma ve kalibrasyonun doğru sonuç verdiğini
kontrol eder. Çalıştırma (proje klasöründen):
    python testler/test_sentetik.py
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from algilama import IsaretBulucu  # noqa: E402
from ayarlar import sozluk  # noqa: E402
from kalibrasyon import homografi_hesapla, kalibrasyon_deseni  # noqa: E402
from masa_durumu import MasaDurumu, satir_sayisi, satirlara_ayir  # noqa: E402

G, Y = 1280, 720
# Masa (projektör) düzleminden kameraya: hafif eğik bakış
KAYNAK = np.float32([[0, 0], [G, 0], [G, Y], [0, Y]])
HEDEF = np.float32([[90, 40], [1200, 70], [1240, 690], [40, 650]])
MASA_TO_KAMERA = cv2.getPerspectiveTransform(KAYNAK, HEDEF)


def kameraya_cevir(masa_goruntusu):
    kare = cv2.warpPerspective(masa_goruntusu, MASA_TO_KAMERA, (G, Y), borderValue=255)
    gurultu = np.random.default_rng(0).normal(0, 4, kare.shape)
    return np.clip(kare.astype(float) * 0.85 + 20 + gurultu, 0, 255).astype(np.uint8)


def kart_koy(masa, kimlik, x, y, kenar=110):
    masa[y:y + kenar, x:x + kenar] = cv2.aruco.generateImageMarker(sozluk(), kimlik, kenar)


def test_kart_ve_sayi_okuma():
    masa = np.full((Y, G), 255, np.uint8)
    # Üst satır 4 7, alt satır 3 8; ikinci 8 (id 18) üçüncü satırda tek başına
    kart_koy(masa, 4, 400, 120)
    kart_koy(masa, 17, 560, 125)   # kopya 1, rakam 7
    kart_koy(masa, 3, 400, 320)
    kart_koy(masa, 8, 560, 315)
    kart_koy(masa, 18, 480, 520)   # aynı rakamın ikinci kopyası
    kare = kameraya_cevir(masa)

    isaretler = IsaretBulucu().bul(kare)
    assert {i.kimlik for i in isaretler} == {4, 17, 3, 8, 18}, isaretler

    durum = MasaDurumu(np.linalg.inv(MASA_TO_KAMERA))
    nesneler = durum.guncelle(isaretler)
    sayilar = [satir_sayisi(s) for s in satirlara_ayir(nesneler)]
    assert sayilar == [47, 38, 8], sayilar

    # Masa koordinatına geri çevrilen köşe, kartın gerçek köşesine yakın olmalı
    kart4 = next(n for n in nesneler if n.kimlik == 4)
    hata = np.linalg.norm(kart4.koseler[0] - [400, 120])
    assert hata < 2.0, hata
    print(f"  kart ve sayı okuma: {sayilar}, köşe hatası {hata:.2f} px")


def test_kayip_kart_hemen_silinmez():
    masa = np.full((Y, G), 255, np.uint8)
    kart_koy(masa, 5, 500, 300)
    bulucu, durum = IsaretBulucu(), MasaDurumu()
    durum.guncelle(bulucu.bul(masa))
    for _ in range(3):  # el kartı kısa süre örttü
        assert len(durum.guncelle([])) == 1
    for _ in range(10):
        durum.guncelle([])
    assert len(durum.nesneler()) == 0
    print("  kısa örtülme titreşim yaratmıyor, kaldırılan kart siliniyor")


def test_kalibrasyon():
    desen, hedefler = kalibrasyon_deseni()
    kare = kameraya_cevir(cv2.cvtColor(desen, cv2.COLOR_BGR2GRAY))
    sonuc = homografi_hesapla(IsaretBulucu().bul(kare), hedefler)
    assert sonuc is not None, "kalibrasyon işaretleri bulunamadı"
    H, hata = sonuc
    noktalar = np.float32([[640, 360], [100, 600], [1180, 100]]).reshape(-1, 1, 2)
    kamerada = cv2.perspectiveTransform(noktalar, MASA_TO_KAMERA)
    geri = cv2.perspectiveTransform(kamerada, H)
    sapma = float(np.max(np.linalg.norm(geri - noktalar, axis=2)))
    assert hata < 2.0 and sapma < 3.0, (hata, sapma)
    print(f"  kalibrasyon: yeniden izdüşüm hatası {hata:.2f} px, test noktası sapması {sapma:.2f} px")


if __name__ == "__main__":
    print(f"OpenCV {cv2.__version__}")
    test_kart_ve_sayi_okuma()
    test_kayip_kart_hemen_silinmez()
    test_kalibrasyon()
    print("Tüm testler geçti.")
