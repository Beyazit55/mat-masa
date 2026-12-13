"""Görevlerin ortak yardımcıları."""
import math

import numpy as np

from gorev_motoru import Cizim


class Kararli:
    """Bir değer `sure` saniye değişmeden kalınca bir kez haber verir.

    Kartı yerleştiren elin titremesi veya kısa algılama kesintileri,
    yarım konmuş bir kartın değerlendirilmesine yol açmasın diye.
    """

    def __init__(self, sure):
        self.sure = sure
        self.deger = None
        self.bas = None
        self.bildirildi = False

    def yeni(self, deger, t):
        if deger != self.deger:
            self.deger, self.bas, self.bildirildi = deger, t, False
        if deger is not None and not self.bildirildi and t - self.bas >= self.sure:
            self.bildirildi = True
            return True
        return False

    def sifirla(self):
        self.deger, self.bas, self.bildirildi = None, None, False


def buyut(koseler, oran):
    m = koseler.mean(axis=0)
    return (m + (koseler - m) * oran).tolist()


def kutu(merkez, yari_g, yari_y=None):
    x, y = merkez
    yari_y = yari_g if yari_y is None else yari_y
    return [(x - yari_g, y - yari_y), (x + yari_g, y - yari_y), (x + yari_g, y + yari_y), (x - yari_g, y + yari_y)]


def onluk_cerceve(merkez, sayi, renk, g=24, r=9):
    """10'luk çerçeve: 2 satır x 5 sütun, `sayi` kadar dolu nokta."""
    x, y = merkez
    ciz = [Cizim("cokgen", "soluk", noktalar=kutu(merkez, g * 2.5, g), kalinlik=1)]
    for i in range(10):
        px, py = x - g * 2 + (i % 5) * g, y - g / 2 + (i // 5) * g
        ciz.append(Cizim("daire", renk if i < sayi else "soluk", merkez=(px, py), r=r,
                         dolu=i < sayi, kalinlik=1))
    return ciz


def dilim(merkez, r, a0, a1, adim=24):
    """Daire dilimi çokgeni; açılar derece, 0 = sağ, saat yönünde (ekran y'si aşağı)."""
    x, y = merkez
    aci = np.radians(np.linspace(a0, a1, adim))
    yay = [(x + r * math.cos(a), y + r * math.sin(a)) for a in aci]
    return [(x, y)] + yay if a1 - a0 < 359 else yay


def yazi(metin, konum, renk="isik", boyut=28):
    return Cizim("yazi", renk, konum=tuple(konum), metin=metin, boyut=boyut)
