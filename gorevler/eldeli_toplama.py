"""Görev 1: Eldeli toplama yolu.

Öğrenci iki sayıyı rakam kartlarıyla alt alta dizer. Sistem birler
basamağından başlayarak sıradaki sütunu aydınlatır, sonucun konacağı yeri
gösterir ve gerekirse eldenin sola geçişini canlandırır. Öğrenci sonuç
kartını yerleştirdikçe bir sonraki basamağa geçilir. Yanlış kartta "yanlış"
denmez; ipucu yeniden ve daha ayrıntılı gösterilir.
"""
import math

from gorev_motoru import Cikti, Cizim, Gorev
from gorevler.ortak import Kararli, buyut, kutu, onluk_cerceve, yazi
from masa_durumu import satir_sayisi, satirlara_ayir

BASAMAK = ["birler", "onlar", "yüzler", "binler"]


def hane(x, c):
    return x // 10 ** c % 10


class EldeliToplama(Gorev):
    ad = "eldeli toplama"

    def baslat(self, motor, t):
        self.faz = "bekle"
        self.a = self.b = None
        self.sayilar = Kararli(0.6)
        self.sonuc = Kararli(0.4)
        self.ipucu = False
        self.onay = None

    def _islem_baslat(self, a, b, motor, t):
        self.a, self.b = a, b
        self.n = max(len(str(a)), len(str(b)))
        self.toplam_sutun = len(str(a + b)) if len(str(a + b)) > self.n else self.n
        self.c = 0
        self.elde = 0
        self.faz = "calis"
        self.ipucu = False
        self.sonuc.sifirla()
        motor.olay(f"başladı: {a} + {b}", "-", t)
        motor.kayit.adim_basladi(t)

    def _sutunlar(self, rs):
        ust = rs[:2]
        self.kenar = sum(n.kenar for n in ust[0]) / len(ust[0])
        araliklar = [r[i].merkez[0] - r[i - 1].merkez[0] for r in ust for i in range(1, len(r))]
        self.aralik = sum(araliklar) / len(araliklar) if araliklar else self.kenar * 1.6
        self.x = []
        for c in range(4):
            xs = [r[-1 - c].merkez[0] for r in ust if len(r) > c]
            self.x.append(sum(xs) / len(xs) if xs else self.x[c - 1] - self.aralik)
        self.ust_y = min(n.merkez[1] for n in ust[0])
        self.alt_y = max(n.merkez[1] for n in ust[1])

    def guncelle(self, g, motor):
        cikti = Cikti()
        rakamlar = [n for n in g.nesneler if n.tur == "rakam"]
        rs = satirlara_ayir(rakamlar)
        aday = (satir_sayisi(rs[0]), satir_sayisi(rs[1])) if len(rs) >= 2 else None
        if self.sayilar.yeni(aday, g.t) and aday != (self.a, self.b):
            self._islem_baslat(*aday, motor, g.t)
        if len(rs) >= 2:
            self._sutunlar(rs)

        d = motor.destek.duzey
        calis = self.faz == "calis" and len(rs) >= 2
        if calis and motor.odak and d >= 1:
            x = self.x[self.c]
            cikti.cizimler.append(Cizim("odak", dikdortgen=(x - self.kenar * .9, 0, x + self.kenar * .9, g.yukseklik)))
        for n in rakamlar:
            cikti.cizimler.append(Cizim("cokgen", "isik", noktalar=buyut(n.koseler, 1.3), kalinlik=2))
        for i, r in enumerate(rs[:2]):
            son = r[-1]
            cikti.cizimler.append(yazi(("+ " if i else "") + str(satir_sayisi(r)),
                                       (son.merkez[0] + son.kenar * 1.9, son.merkez[1]), boyut=32))
        if self.onay and g.t - self.onay[1] < 1.2:
            cikti.cizimler.append(Cizim("onay", merkez=self.onay[0]))

        if self.faz == "bekle":
            cikti.yonerge = ("Toplanacak iki sayıyı kartlarla alt alta dizin." if not rs
                             else "İkinci sayıyı birinci sayının altına dizin.")
            return cikti
        if self.faz == "bitti":
            cikti.yonerge = f"Harika! {self.a} + {self.b} = {self.a + self.b}. Yeni işlem için kartları değiştirin."
            cikti.bitti = True
            return cikti
        if not calis:
            cikti.yonerge = "Sayı kartları görünmüyor. Kartları kameranın görebileceği yere koyun."
            return cikti

        if self.c < self.n:
            da, db = hane(self.a, self.c), hane(self.b, self.c)
            toplam = da + db + self.elde
        else:
            da = db = 0
            toplam = self.elde
        beklenen = toplam % 10 if self.c < self.n else self.elde

        # Sonuç satırında bu sütuna konan kart
        k, x = self.kenar, self.x[self.c]
        sonuc_karti = next((n for n in rakamlar if n.merkez[1] > self.alt_y + k * .8
                            and abs(n.merkez[0] - x) < k * .75), None)
        anahtar = (sonuc_karti.kimlik, sonuc_karti.deger) if sonuc_karti else None
        if self.sonuc.yeni(anahtar, g.t):
            adim = BASAMAK[self.c]
            if sonuc_karti.deger == beklenen:
                motor.dogru(adim, g.t)
                self.onay = (tuple(sonuc_karti.merkez), g.t)
                self.elde = toplam // 10 if self.c < self.n else 0
                self.c += 1
                self.ipucu = False
                if self.c >= self.toplam_sutun:
                    self.faz = "bitti"
                    motor.olay("işlem tamam", "-", g.t)
                    return self.guncelle(g, motor)
                d = motor.destek.duzey
                k, x = self.kenar, self.x[self.c]
                if self.c < self.n:
                    da, db = hane(self.a, self.c), hane(self.b, self.c)
                    toplam = da + db + self.elde
                else:
                    toplam = self.elde
            else:
                motor.hata(adim, str(sonuc_karti.deger), g.t)
                self.ipucu = True
                d = motor.destek.duzey

        cikti.yonerge = self._yonerge(d, da, db, toplam)
        self._ipuclari(cikti.cizimler, d, k, x, da, db, toplam, g.t)
        return cikti

    def _yonerge(self, d, da, db, toplam):
        ad = BASAMAK[self.c].capitalize()
        if self.c >= self.n:
            return f"Elde kalan {self.elde} onluğu yeni basamağa yazın: sonucun en soluna {self.elde} koyun."
        ekle = f" ve eldeki {self.elde}" if self.elde else ""
        if self.ipucu or d == 3:
            if toplam >= 10:
                return (f"{ad} basamağı: {da} + {db}{ekle} = {toplam}. On tanesi bir onluk olup sola geçer, "
                        f"{toplam % 10} kalır. Sonuca {toplam % 10} koyun.")
            return f"{ad} basamağı: {da} + {db}{ekle} = {toplam}. Sonuç satırına {toplam} kartını koyun."
        if d == 2:
            return f"{ad} basamağını topla: {da} + {db}{ekle}. Sonucu ışıklı kutuya koy."
        if d == 1:
            return "Işıklı sütunu topla, sonucu altına koy."
        return "Sıradaki basamak."

    def _ipuclari(self, ciz, d, k, x, da, db, toplam, t):
        u = self.ust_y - k * 1.1
        a = self.alt_y + k * 2.1
        if d >= 1:
            ciz.append(Cizim("cokgen", "isik", noktalar=kutu((x, (u + a + k * .9) / 2), k * .85, (a + k * .9 - u) / 2), kalinlik=2))
            nabiz = .55 + .35 * math.sin(t * 4)
            ciz.append(Cizim("cokgen", "isik", noktalar=kutu((x, a), k * .6), dolu=True, alfa=.2 * nabiz))
            ciz.append(Cizim("cokgen", "isik", noktalar=kutu((x, a), k * .6), kalinlik=3))
            ciz.append(yazi("?", (x, a), boyut=36))
        if self.elde and d >= 1:
            ciz.append(Cizim("daire", "vurgu", merkez=(x, u - 22), r=17, dolu=True))
            ciz.append(yazi(f"+{self.elde}", (x, u - 22), "beyaz", 20))
        if self.c < self.n and (d >= 2 or self.ipucu):
            nx = self.x[0] + k * 4.6
            ciz += onluk_cerceve((nx, self.ust_y), da, "isik")
            ciz += onluk_cerceve((nx, self.alt_y), db, "vurgu")
            if toplam >= 10:
                hedef = (x - self.aralik, u - 4)
                kontrol = (x - self.aralik / 2, u - k * 1.1)
                ciz.append(Cizim("ok", "vurgu", noktalar=[(x, u - 4), kontrol, hedef], kalinlik=4))
                if d >= 3 or self.ipucu:  # "10" topu sola akar
                    p = (t % 1.8) / 1.8
                    bx = (1 - p) ** 2 * x + 2 * (1 - p) * p * kontrol[0] + p * p * hedef[0]
                    by = (1 - p) ** 2 * (u - 4) + 2 * (1 - p) * p * kontrol[1] + p * p * hedef[1]
                    ciz.append(Cizim("daire", "vurgu", merkez=(bx, by), r=15, dolu=True))
                    ciz.append(yazi("10", (bx, by), "beyaz", 16))
