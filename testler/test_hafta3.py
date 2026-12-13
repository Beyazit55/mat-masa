"""3. hafta testleri: görev motoru, azalan destek ve üç görev baştan sona.

Kamera yoktur; masa durumu elle kurulur ve zaman adım adım ilerletilir.
Çalıştırma (proje klasöründen):
    python testler/test_hafta3.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ayarlar import kart_tanimi  # noqa: E402
from gorev_motoru import Destek, Girdi, GorevMotoru  # noqa: E402
from gorevler import CevreAlan, EldeliToplama, KesirBirlestirme  # noqa: E402
from kalem import KalemOlayi  # noqa: E402
from masa_durumu import Nesne  # noqa: E402
from sunum import sahneyi_ciz  # noqa: E402

TUVAL = np.zeros((720, 1280, 3), np.uint8)


def kart(kimlik, x, y, kenar=56.0):
    h = kenar / 2
    tur, deger = kart_tanimi(kimlik)
    return Nesne(kimlik, tur, deger, np.array([[x - h, y - h], [x + h, y - h], [x + h, y + h], [x - h, y + h]]))


class Saat:
    def __init__(self):
        self.t = 0.0

    def calistir(self, motor, nesneler, sure, imlec=None, kalem=None, adim=1 / 30):
        """`sure` saniye boyunca aynı masa durumuyla kareler gönderir; son çıktıyı döndürür."""
        cikti = None
        son = self.t + sure
        while self.t < son:
            cikti = motor.guncelle(Girdi(nesneler, self.t, imlec, kalem))
            sahneyi_ciz(TUVAL.copy(), cikti.cizimler)  # çizim hatası olmasın
            kalem = None if kalem is not None and kalem.tur in ("bas", "birak") else kalem
            self.t += adim
        return cikti


def olaylar(motor):
    return [s["olay"] for s in motor.kayit.satirlar]


def test_destek():
    d = Destek()
    assert [d.dogru() for _ in range(3)] == [False, False, True] and d.duzey == 2
    d.hata()
    assert d.duzey == 2
    d.hata()
    assert d.duzey == 3, "aynı adımda 2 takılma desteği artırmalı"
    d.dogru()
    assert d.seri == 0, "hatalı adımdan sonraki doğru seriyi başlatmaz"
    print("  destek: 3 doğru → azalır, 2 takılma → artar")


def test_eldeli_toplama():
    m, s = GorevMotoru([EldeliToplama()]), Saat()
    ust = [kart(4, 520, 150), kart(7, 620, 150), kart(3, 520, 290), kart(8, 620, 290)]
    c = s.calistir(m, ust, 1.0)
    assert "7 + 8 = 15" in c.yonerge, c.yonerge
    c = s.calistir(m, ust + [kart(1, 620, 410)], 0.8)          # yanlış kart
    assert "yanlış" not in c.yonerge.lower()
    c = s.calistir(m, ust + [kart(5, 620, 410)], 0.8)          # doğru
    assert "eldeki 1" in c.yonerge, c.yonerge
    c = s.calistir(m, ust + [kart(5, 620, 410), kart(8, 520, 410)], 0.8)
    assert c.bitti and "85" in c.yonerge, c.yonerge
    assert olaylar(m) == ["başladı: 47 + 38", "yeniden dene (1)", "doğru", "doğru", "işlem tamam"], olaylar(m)
    print(f"  eldeli toplama 47+38: {' → '.join(olaylar(m))}")


def test_son_elde():
    m, s = GorevMotoru([EldeliToplama()], Destek(duzey=1)), Saat()
    ust = [kart(9, 520, 150), kart(5, 620, 150), kart(1, 520, 290), kart(7, 620, 290)]
    s.calistir(m, ust, 1.0)
    sonuc = [kart(2, 620, 410)]
    s.calistir(m, ust + sonuc, 0.8)
    sonuc.append(kart(11, 520, 410))                            # 1 (ikinci kopya)
    c = s.calistir(m, ust + sonuc, 0.8)
    assert "en soluna 1" in c.yonerge, c.yonerge
    sonuc.append(kart(21, 420, 410))
    c = s.calistir(m, ust + sonuc, 0.8)
    assert c.bitti and "112" in c.yonerge, c.yonerge
    print("  eldeli toplama 95+17=112: son elde yeni basamağa yazıldı")


def test_cevre_alan():
    for kimlik, cevre, alan in [(60, "40", "100"), (61, "36", "72"), (62, "48", "96")]:
        m, s = GorevMotoru([CevreAlan()]), Saat()
        sekil = [kart(kimlik, 420, 380, kenar=4 * 22)]            # 1 cm = 22 piksel
        s.calistir(m, sekil, 0.8 + 1.4 * 4 + 0.2)                  # kenar gösterimi biter
        gorev = m.gorev
        assert gorev.faz == "cevre_soru", gorev.faz
        assert gorev.dogru_cevap == cevre, (gorev.dogru_cevap, cevre)
        hedef = {h.ad: h for h in gorev._hedefler(Girdi([], 0))}
        yanlis = next(a for a in hedef if a != cevre)
        s.calistir(m, sekil, 1.5, imlec=hedef[yanlis].merkez)      # parmakla yanlış seçenek
        s.calistir(m, sekil, 0.3)
        s.calistir(m, sekil, 0.2, kalem=KalemOlayi("bas", np.array(hedef[cevre].merkez)))
        s.calistir(m, sekil, 3.0)                                  # alan gösterimi
        assert gorev.faz == "alan_soru" and gorev.dogru_cevap == alan, (gorev.faz, gorev.dogru_cevap)
        hedef = {h.ad: h for h in gorev._hedefler(Girdi([], 0))}
        c = s.calistir(m, sekil, 1.5, imlec=hedef[alan].merkez)
        assert c.bitti, c.yonerge
    print(f"  çevre-alan: kare 40/100, dikdörtgen 36/72, üçgen 48/96 · {' → '.join(olaylar(m))}")


def test_kesir():
    m, s = GorevMotoru([KesirBirlestirme()]), Saat()
    g = m.gorev
    s.calistir(m, [], 0.1)
    ev = lambda p: (p.ev[0] * 1280, p.ev[1] * 720)  # noqa: E731
    yuva = lambda i: g._yuva_merkezi(i, *g._yerlesim(Girdi([], 0)))  # noqa: E731
    ucte_bir = g.parcalar[3]
    s.calistir(m, [], 1.2, imlec=ev(ucte_bir))
    assert g.tutulan is ucte_bir
    s.calistir(m, [], 1.2, imlec=yuva(1))                       # 1/3 → 1/4 yuvası: uymaz
    assert g.tutulan is None and ucte_bir.yuva is None and "uymuyor" in s.calistir(m, [], 0.1).yonerge
    for p, i in [(g.parcalar[0], 0), (g.parcalar[1], 1)]:      # parmakla
        s.calistir(m, [], 0.3)
        s.calistir(m, [], 1.2, imlec=ev(p))
        s.calistir(m, [], 1.2, imlec=yuva(i))
        assert p.yuva == i, (p.ad, p.yuva)
    p = g.parcalar[2]                                           # kalemle sürükle-bırak
    s.calistir(m, [], 0.1, kalem=KalemOlayi("bas", np.array(ev(p))))
    s.calistir(m, [], 0.2, kalem=KalemOlayi("surukle", np.array(yuva(2))))
    c = s.calistir(m, [], 0.1, kalem=KalemOlayi("birak", np.array(yuva(2))))
    assert c.bitti and "= 1" in c.yonerge, c.yonerge
    print(f"  kesir: {' → '.join(olaylar(m))}")


def test_motor_gorev_degisimi():
    m, s = GorevMotoru([EldeliToplama(), CevreAlan(), KesirBirlestirme()]), Saat()
    for i in range(3):
        c = s.calistir(m, [], 0.1)
        assert c.yonerge, m.gorev.ad
        m.sonraki()
    assert m.indeks == 0
    print("  motor: üç görev arasında geçiş ve boş masa durumunda yönerge var")


if __name__ == "__main__":
    test_destek()
    test_eldeli_toplama()
    test_son_elde()
    test_cevre_alan()
    test_kesir()
    test_motor_gorev_degisimi()
    print("Tüm testler geçti.")
