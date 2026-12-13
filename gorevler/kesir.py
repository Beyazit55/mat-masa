"""Görev 3: Kesir birleştirme.

Masaya bir bütün daire ve çevresinde kesir parçaları yansır (1/2, 1/4, 1/4
ve uymayan bir 1/3). Parçalar fiziksel değildir; kart gerekmez. Öğrenci bir
parçayı seçer (parmağı üzerinde bekleterek ya da kalemle dokunarak), parça
parmağı izler; boş bir yuvanın üzerinde bekletince oraya bırakılır. Parça
yuvaya uymazsa "yanlış" denmez, parça yerine döner ve ipucu verilir.
"""
from dataclasses import dataclass

import numpy as np

from bekletme import BekletmeSecici, Hedef
from gorev_motoru import Cikti, Cizim, Gorev
from gorevler.ortak import dilim, yazi


@dataclass
class Parca:
    ad: str
    pay: int
    payda: int
    ev: tuple          # tepsideki konumu (oranlı: 0-1)
    yuva: int = None   # yerleştiği yuva


# Yuvalar: (başlangıç açısı, bitiş açısı, kesir adı). 0° sağ, saat yönünde.
YUVALAR = [(-90, 90, "1/2"), (90, 180, "1/4"), (180, 270, "1/4")]


class KesirBirlestirme(Gorev):
    ad = "kesir birleştirme"

    def baslat(self, motor, t):
        self.parcalar = [Parca("1/2", 1, 2, (.68, .3)), Parca("1/4", 1, 4, (.64, .76)),
                         Parca("1/4", 1, 4, (.84, .76)), Parca("1/3", 1, 3, (.9, .34))]
        self.tutulan = None
        self.konum = None
        self.secici = None
        self.secici_anahtar = None
        self.ipucu = False
        self.mesaj = ""
        self.bitti = False

    def _yerlesim(self, g):
        m = (g.genislik * .3, g.yukseklik * .52)
        return m, g.yukseklik * .3

    def _parca_cokgeni(self, p, konum, r):
        aci = 360 * p.pay / p.payda
        poly = np.array(dilim((0, 0), r, -aci / 2 - 90, aci / 2 - 90))
        poly = poly - poly.mean(axis=0)
        return [tuple(v) for v in poly + konum]

    def guncelle(self, g, motor):
        cikti = Cikti()
        ciz = cikti.cizimler
        merkez, r = self._yerlesim(g)
        d = motor.destek.duzey
        bos = [i for i in range(len(YUVALAR)) if not any(p.yuva == i for p in self.parcalar)]

        # Bütün daire ve yuvalar
        ciz.append(Cizim("daire", "isik", merkez=merkez, r=r, kalinlik=3))
        for i, (a0, a1, ad) in enumerate(YUVALAR):
            dolu = next((p for p in self.parcalar if p.yuva == i), None)
            if dolu:
                ciz.append(Cizim("cokgen", "isik", noktalar=dilim(merkez, r, a0, a1), dolu=True, alfa=.55))
                ciz.append(Cizim("cokgen", "isik", noktalar=dilim(merkez, r, a0, a1), kalinlik=2))
            elif d >= 1 or self.ipucu:
                ciz.append(Cizim("cokgen", "soluk", noktalar=dilim(merkez, r, a0, a1), kalinlik=2))
            orta = np.radians((a0 + a1) / 2)
            yer = (merkez[0] + r * .55 * np.cos(orta), merkez[1] + r * .55 * np.sin(orta))
            if dolu or d >= 2 or self.ipucu:
                ciz.append(yazi(ad, yer, "beyaz" if dolu else "soluk", 30))

        if self.bitti:
            ciz.append(yazi("1/2 + 1/4 + 1/4 = 1", (merkez[0], merkez[1] + r + 46), "dogru", 34))
            cikti.yonerge = "Harika! Parçalar bütünü tamamladı: 1/2 + 1/4 + 1/4 = 1."
            cikti.bitti = True
            return cikti

        # Hedefler: tutulan parça yoksa parçalar, varsa boş yuvalar
        if self.tutulan is None:
            hedefler = [Hedef(str(i), self._ev(p, g), r * .26) for i, p in enumerate(self.parcalar) if p.yuva is None]
        else:
            hedefler = [Hedef("y" + str(i), self._yuva_merkezi(i, merkez, r), r * .34) for i in bos]
        anahtar = tuple(h.ad for h in hedefler)
        if anahtar != self.secici_anahtar:
            self.secici, self.secici_anahtar = BekletmeSecici(hedefler, sure=1.0), anahtar
        imlec = g.imlec
        if g.kalem is not None:
            imlec = g.kalem.konum
        secilen = self.secici.guncelle(imlec, g.t)
        if g.kalem is not None and g.kalem.tur == "bas":
            secilen = next((h.ad for h in hedefler if h.icinde(g.kalem.konum)), None)
        if g.kalem is not None and g.kalem.tur == "birak" and self.tutulan is not None:
            secilen = next((h.ad for h in hedefler if h.icinde(g.kalem.konum)), "geri")

        if secilen is not None and self.tutulan is None and not secilen.startswith("y"):
            self.tutulan = self.parcalar[int(secilen)]
            self.mesaj = ""
        elif secilen is not None and self.tutulan is not None:
            p = self.tutulan
            if secilen == "geri":
                self.tutulan = None
            else:
                i = int(secilen[1:])
                if YUVALAR[i][2] == p.ad:
                    p.yuva = i
                    motor.dogru(p.ad, g.t)
                    self.ipucu = False
                    self.mesaj = ""
                    if all(any(q.yuva == j for q in self.parcalar) for j in range(len(YUVALAR))):
                        self.bitti = True
                        motor.olay("görev tamam", "-", g.t)
                else:
                    motor.hata(p.ad, f"{p.ad} → {YUVALAR[i][2]}", g.t)
                    self.ipucu = True
                    self.mesaj = (f"{p.ad} parçası bu boşluğa uymuyor. Boşluk {YUVALAR[i][2]} büyüklüğünde."
                                  if p.ad != "1/3" else "1/3 parçası bu bütünün hiçbir boşluğuna uymuyor. Başka bir parça seç.")
                self.tutulan = None
            self.secici_anahtar = None

        # Parçalar
        for p in self.parcalar:
            if p.yuva is not None:
                continue
            konum = imlec if (p is self.tutulan and imlec is not None) else self._ev(p, g)
            renk = "vurgu" if p is self.tutulan else "isik"
            # Tepsideki parçalar bütünün %62'si boyutunda: üst üste binmesinler
            cokgen = self._parca_cokgeni(p, konum, r * .62)
            ciz.append(Cizim("cokgen", renk, noktalar=cokgen, dolu=True, alfa=.45))
            ciz.append(Cizim("cokgen", renk, noktalar=cokgen, kalinlik=2))
            ciz.append(yazi(p.ad, konum, "beyaz", 28))
        for h in self.secici.hedefler:
            if self.secici.aday is h:
                a = 360 * self.secici.ilerleme(g.t)
                yay = [(h.merkez[0] + (h.yaricap + 8) * np.cos(np.radians(s - 90)),
                        h.merkez[1] + (h.yaricap + 8) * np.sin(np.radians(s - 90))) for s in np.linspace(0, a, 30)]
                if len(yay) > 1:
                    ciz.append(Cizim("cizgi", "vurgu", noktalar=yay, kalinlik=6))

        if self.mesaj:
            cikti.yonerge = self.mesaj
        elif self.tutulan is not None:
            cikti.yonerge = (f"{self.tutulan.ad} parçasını uygun boşluğun üzerine götür ve bekle."
                             if d >= 2 else "Parçayı yerleştir.")
        else:
            cikti.yonerge = ("Bütünü tamamlayacak parçalardan birini seç: parmağını parçanın üzerinde beklet."
                             if d >= 2 else "Bir parça seç.")
        return cikti

    def _ev(self, p, g):
        return (p.ev[0] * g.genislik, p.ev[1] * g.yukseklik)

    def _yuva_merkezi(self, i, merkez, r):
        a0, a1, _ = YUVALAR[i]
        orta = np.radians((a0 + a1) / 2)
        return (merkez[0] + r * .55 * np.cos(orta), merkez[1] + r * .55 * np.sin(orta))
