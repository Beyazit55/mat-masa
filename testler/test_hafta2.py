"""2. hafta testleri: kalem ucu bulma, bas/sürükle/bırak, bekletme ile seçim.

Çalıştırma (proje klasöründen):
    python testler/test_hafta2.py
"""
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bekletme import BekletmeSecici, Hedef  # noqa: E402
from el_takibi import normalize_noktayi_masaya  # noqa: E402
from kalem import KalemTakibi, kalem_ucu_bul  # noqa: E402


def masa_goruntusu(led=None, renk=(255, 255, 255)):
    rng = np.random.default_rng(1)
    kare = np.clip(rng.normal(150, 12, (720, 1280, 3)), 0, 255).astype(np.uint8)
    cv2.rectangle(kare, (100, 100), (500, 400), (250, 250, 250), -1)   # parlak kâğıt (büyük)
    cv2.line(kare, (700, 100), (1100, 110), (255, 255, 255), 3)       # yansıma çizgisi
    if led is not None:
        cv2.circle(kare, led, 4, renk, -1)
    return kare


def test_kalem_ucu():
    assert kalem_ucu_bul(masa_goruntusu()) is None, "LED yokken yanlış algılama"
    uc = kalem_ucu_bul(masa_goruntusu((900, 500)))
    assert uc is not None and np.hypot(uc[0] - 900, uc[1] - 500) < 1.5, uc
    yesil = masa_goruntusu((640, 600), renk=(60, 255, 60))
    uc = kalem_ucu_bul(yesil, mod="renk")
    assert uc is not None and np.hypot(uc[0] - 640, uc[1] - 600) < 1.5, uc
    print("  kalem ucu: büyük parlak alan ve çizgi elendi, LED bulundu (ir ve renk)")


def test_kalem_olaylari():
    t = KalemTakibi()
    olaylar = [t.guncelle(p) for p in
               [None, (10, 10), (12, 10), (14, 10), None, (16, 10), None, None, None]]
    turler = [o.tur if o else "-" for o in olaylar]
    # 1 karelik kayıp bırakma sayılmaz; 3 kare kayıp bırakmadır
    assert turler == ["-", "-", "bas", "surukle", "-", "surukle", "-", "-", "birak"], turler
    print(f"  kalem olayları: {' '.join(turler)}")


def test_bekletme():
    h = Hedef("A", (100, 100), 50)
    s = BekletmeSecici([h], sure=1.0, tolerans=0.25)
    assert s.guncelle((100, 100), 0.0) is None
    assert s.guncelle((105, 100), 0.5) is None
    assert s.guncelle((400, 400), 0.6) is None      # kısa titreme: sıfırlanmaz
    assert s.guncelle((100, 100), 0.7) is None
    assert s.guncelle((100, 100), 1.0) == "A"
    assert s.guncelle((100, 100), 2.5) is None      # ikinci kez seçilmez
    s.guncelle(None, 3.0)                            # çıktı
    assert s.aday is None
    assert s.guncelle((100, 100), 3.1) is None
    assert s.guncelle((100, 100), 4.2) == "A"       # yeniden girince seçilir
    print("  bekletme: titreme toleransı, tek seçim ve yeniden seçim doğru")


def test_parmak_koordinati():
    p = normalize_noktayi_masaya(0.5, 0.25, 1280, 720, np.eye(3))
    assert np.allclose(p, [640, 180]), p
    print("  parmak koordinatı dönüşümü doğru")


if __name__ == "__main__":
    test_kalem_ucu()
    test_kalem_olaylari()
    test_bekletme()
    test_parmak_koordinati()
    print("Tüm testler geçti.")
