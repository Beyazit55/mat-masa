"""Görev 2: Şeklin çevresi ve alanı.

Öğrenci bir şekil kartını (kare, dikdörtgen, dik üçgen) masaya koyar.
Kenarlar sırayla yanar ve uzunlukları yazılır; ardından masaya yansıyan
üç seçenekten çevreyi seçer. Sonra şeklin içi birim karelerle dolar ve
alanı seçer. Seçim kalemle dokunarak ya da parmağı seçeneğin üzerinde
bekleterek yapılır.
"""
import math

import numpy as np

from ayarlar import SEKIL_ISARET_CM, SEKILLER
from bekletme import BekletmeSecici, Hedef
from gorev_motoru import Cikti, Cizim, Gorev
from gorevler.ortak import Kararli, yazi

KENAR_SURESI = 1.4  # her kenarın vurgulanma süresi (sn)


def sekil_noktalari(nesne, cm_noktalar):
    """Santimetre cinsinden şekil köşelerini masa koordinatına çevirir."""
    k = nesne.koseler
    ex = (k[1] - k[0]) / SEKIL_ISARET_CM
    ey = (k[3] - k[0]) / SEKIL_ISARET_CM
    m = k.mean(axis=0)
    return [m + ex * x + ey * y for x, y in cm_noktalar]


def cevre_ve_alan(cm):
    n = len(cm)
    kenarlar = [math.dist(cm[i], cm[(i + 1) % n]) for i in range(n)]
    alan = abs(sum(cm[i][0] * cm[(i + 1) % n][1] - cm[(i + 1) % n][0] * cm[i][1] for i in range(n))) / 2
    return kenarlar, round(sum(kenarlar), 1), round(alan, 1)


def sayi(x):
    return str(int(x)) if float(x).is_integer() else f"{x:.1f}".replace(".", ",")


def kesisim(cm, eksen, deger):
    """Dışbükey çokgenin x=deger (eksen 0) veya y=deger (eksen 1) çizgisiyle kesiştiği aralık."""
    vs = []
    n = len(cm)
    for i in range(n):
        p, q = cm[i], cm[(i + 1) % n]
        a, b = p[eksen], q[eksen]
        if (a - deger) * (b - deger) <= 0 and a != b:
            s = (deger - a) / (b - a)
            vs.append(p[1 - eksen] + s * (q[1 - eksen] - p[1 - eksen]))
    return (min(vs), max(vs)) if len(vs) >= 2 else None


class CevreAlan(Gorev):
    ad = "çevre ve alan"

    def baslat(self, motor, t):
        self.faz = "bekle"
        self.sekil = None
        self.kararli = Kararli(0.6)
        self.ipucu = False
        self.secici = None
        self.secenekler = []

    def _sekil_baslat(self, nesne, motor, t):
        self.sekil = nesne.kimlik
        self.ad_, self.cm = SEKILLER[nesne.kimlik]
        self.kenarlar, self.cevre, self.alan = cevre_ve_alan(self.cm)
        self.faz = "kenarlar" if motor.destek.duzey >= 1 else "cevre_soru"
        self.faz_bas = t
        self.ipucu = False
        self._secenek_kur("cevre", motor)
        motor.olay(f"şekil: {self.ad_}", "-", t)
        motor.kayit.adim_basladi(t)

    def _secenek_kur(self, soru, motor):
        dogru = self.cevre if soru == "cevre" else self.alan
        yanlislar = ([self.alan, dogru / 2] if soru == "cevre" else [self.cevre, dogru * 2])
        yanlislar = [y for y in yanlislar if y != dogru] + [dogru + 4]
        degerler = sorted({dogru, *yanlislar[:2]})
        self.dogru_cevap = sayi(dogru)
        self.secenekler = [sayi(v) for v in degerler]
        self.soru = soru

    def _hedefler(self, g):
        x = g.genislik * 0.82
        return [Hedef(s, (x, g.yukseklik * (0.25 + 0.25 * i)), 58) for i, s in enumerate(self.secenekler)]

    def guncelle(self, g, motor):
        cikti = Cikti()
        sekiller = [n for n in g.nesneler if n.tur == "sekil"]
        nesne = sekiller[0] if sekiller else None
        if self.kararli.yeni(nesne.kimlik if nesne else None, g.t) and nesne.kimlik != self.sekil:
            self._sekil_baslat(nesne, motor, g.t)
            self.secici = None

        if self.faz == "bekle":
            cikti.yonerge = "Bir şekil kartını (kare, dikdörtgen veya üçgen) masaya koyun."
            return cikti
        if nesne is None or nesne.kimlik != self.sekil:
            cikti.yonerge = "Şekil kartı görünmüyor. Kartı masaya geri koyun."
            return cikti

        d = motor.destek.duzey
        p = sekil_noktalari(nesne, self.cm)
        merkez = np.mean(p, axis=0)
        ciz = cikti.cizimler
        ciz.append(Cizim("cokgen", "isik", noktalar=[tuple(v) for v in p], kalinlik=2))

        # 1) Kenarlar sırayla
        if self.faz == "kenarlar":
            i = int((g.t - self.faz_bas) / KENAR_SURESI)
            if i >= len(p):
                self.faz, self.faz_bas = "cevre_soru", g.t
            else:
                for j in range(i + 1):
                    self._kenar(ciz, p, j, merkez, vurgu=j == i)
                cikti.yonerge = f"{self.ad_.capitalize()}: {j + 1}. kenar {sayi(self.kenarlar[j])} cm."
                return cikti

        # 2) / 4) Soru: seçenekler
        if self.faz in ("cevre_soru", "alan_soru"):
            if d >= 1 or self.ipucu:
                for j in range(len(p)):
                    self._kenar(ciz, p, j, merkez, vurgu=False)
            if self.faz == "alan_soru" and (d >= 2 or self.ipucu):
                self._birim_kareler(ciz, nesne)
            hedefler = self._hedefler(g)
            if self.secici is None or [h.ad for h in self.secici.hedefler] != [h.ad for h in hedefler]:
                self.secici = BekletmeSecici(hedefler)
            secilen = self.secici.guncelle(g.imlec, g.t) if g.imlec is not None else self.secici.guncelle(None, g.t)
            if g.kalem is not None and g.kalem.tur == "bas":
                secilen = next((h.ad for h in hedefler if h.icinde(g.kalem.konum)), secilen)
            for h in hedefler:
                aday = self.secici.aday is h
                ciz.append(Cizim("daire", "isik", merkez=h.merkez, r=h.yaricap, kalinlik=4 if aday else 2))
                if aday:
                    a = 360 * self.secici.ilerleme(g.t)
                    yay = [(h.merkez[0] + (h.yaricap + 10) * math.cos(math.radians(-90 + s)),
                            h.merkez[1] + (h.yaricap + 10) * math.sin(math.radians(-90 + s)))
                           for s in np.linspace(0, a, 30)]
                    if len(yay) > 1:
                        ciz.append(Cizim("cizgi", "vurgu", noktalar=yay, kalinlik=6))
                birim = "cm" if self.soru == "cevre" else "birim kare"
                ciz.append(yazi(h.ad, (h.merkez[0], h.merkez[1] - 9), "beyaz", 28))
                ciz.append(yazi(birim, (h.merkez[0], h.merkez[1] + 19), "beyaz", 15))
            if secilen:
                adim = "çevre" if self.soru == "cevre" else "alan"
                if secilen == self.dogru_cevap:
                    motor.dogru(adim, g.t)
                    self.ipucu = False
                    self.secici = None
                    if self.soru == "cevre":
                        self.faz, self.faz_bas = "alan_goster", g.t
                        self._secenek_kur("alan", motor)
                    else:
                        self.faz = "bitti"
                        motor.olay("görev tamam", "-", g.t)
                else:
                    motor.hata(adim, secilen, g.t)
                    self.ipucu = True
            if self.faz in ("cevre_soru", "alan_soru"):
                cikti.yonerge = self._soru_yonergesi(d)
                return cikti

        # 3) Alan gösterimi
        if self.faz == "alan_goster":
            if g.t - self.faz_bas > 2.5 or d == 0:
                self.faz = "alan_soru"
            self._birim_kareler(ciz, nesne)
            cikti.yonerge = f"Şeklin içi birim karelerle doluyor. Çevresi {sayi(self.cevre)} cm idi."
            return cikti

        # 5) Bitti
        self._birim_kareler(ciz, nesne)
        cikti.yonerge = f"Harika! {self.ad_.capitalize()}: çevre {sayi(self.cevre)} cm, alan {sayi(self.alan)} birim kare."
        cikti.bitti = True
        return cikti

    def _soru_yonergesi(self, d):
        uzunluklar = " + ".join(sayi(k) for k in self.kenarlar)
        if self.soru == "cevre":
            if self.ipucu or d == 3:
                return f"Çevre, kenarların toplamıdır: {uzunluklar}. Doğru sayının üzerinde bekle."
            return "Şeklin çevresi kaç cm? Doğru seçeneği seç."
        if self.ipucu or d == 3:
            if self.ad_ == "dik üçgen":
                a, b = sorted(self.kenarlar)[:2]
                return f"Üçgen, {sayi(a)} × {sayi(b)} dikdörtgenin yarısıdır. Alanı seç."
            a, b = self.kenarlar[0], self.kenarlar[1]
            return f"Alan = {sayi(a)} × {sayi(b)} birim kare. Doğru sayının üzerinde bekle."
        return "Şeklin alanı kaç birim kare? Doğru seçeneği seç."

    def _kenar(self, ciz, p, j, merkez, vurgu):
        a, b = p[j], p[(j + 1) % len(p)]
        ciz.append(Cizim("cizgi", "vurgu" if vurgu else "isik", noktalar=[tuple(a), tuple(b)], kalinlik=8 if vurgu else 4))
        orta = (a + b) / 2
        disa = orta - merkez
        disa = disa / (np.linalg.norm(disa) + 1e-6) * 34
        ciz.append(yazi(f"{sayi(self.kenarlar[j])} cm", tuple(orta + disa), "beyaz", 24))

    def _birim_kareler(self, ciz, nesne):
        cm = self.cm
        xs, ys = [v[0] for v in cm], [v[1] for v in cm]
        for eksen, (alt, ust) in enumerate([(min(xs), max(xs)), (min(ys), max(ys))]):
            for c in range(math.ceil(alt), math.floor(ust) + 1):
                aralik = kesisim(cm, eksen, c)
                if aralik is None:
                    continue
                u = [(c, aralik[0]), (c, aralik[1])] if eksen == 0 else [(aralik[0], c), (aralik[1], c)]
                q = sekil_noktalari(nesne, u)
                ciz.append(Cizim("cizgi", "soluk", noktalar=[tuple(v) for v in q], kalinlik=1))
        if self.ad_ == "dik üçgen":  # tamamlayan dikdörtgen: alanın yarısı olduğu görülsün
            kutu_cm = [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]
            ciz.append(Cizim("cokgen", "vurgu", noktalar=[tuple(v) for v in sekil_noktalari(nesne, kutu_cm)], kalinlik=2))
