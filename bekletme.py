"""Bekletme (dwell) ile seçim.

Parmak veya imleç bir hedefin üzerinde `sure` saniye kalırsa hedef seçilir.
İnce motor kısıtlılığı olan öğrenciler için tıklama/basma gerektirmez.
Hedef büyüklüğü ve bekleme süresi profil ayarıdır.
"""
from dataclasses import dataclass

import numpy as np


@dataclass
class Hedef:
    ad: str
    merkez: tuple
    yaricap: float

    def icinde(self, nokta):
        return nokta is not None and np.hypot(
            nokta[0] - self.merkez[0], nokta[1] - self.merkez[1]) <= self.yaricap


class BekletmeSecici:
    def __init__(self, hedefler, sure=1.2, tolerans=0.25):
        """tolerans: noktanın hedeften kısa süre çıkmasına izin verilen saniye
        (el titremesi seçimi sıfırlamasın diye)."""
        self.hedefler = list(hedefler)
        self.sure = sure
        self.tolerans = tolerans
        self.aday = None
        self._baslangic = None
        self._son_icinde = None
        self._secildi = False

    def ilerleme(self, simdi):
        """Adayın dolma oranı 0-1 (halka animasyonu için)."""
        if self.aday is None or self._baslangic is None:
            return 0.0
        if self.sure <= 0:
            return 1.0
        return min(1.0, (simdi - self._baslangic) / self.sure)

    def guncelle(self, nokta, simdi):
        """Seçim tamamlandıysa hedefin adını, değilse None döndürür.

        Aynı hedef, nokta çıkıp tekrar girmeden ikinci kez seçilmez.
        """
        bulunan = next((h for h in self.hedefler if h.icinde(nokta)), None)

        if bulunan is not None and bulunan is self.aday:
            self._son_icinde = simdi
        elif bulunan is not None:
            self.aday, self._baslangic, self._son_icinde = bulunan, simdi, simdi
            self._secildi = False
        elif self.aday is not None and simdi - self._son_icinde > self.tolerans:
            self.aday, self._baslangic, self._secildi = None, None, False

        if (self.aday is not None and not self._secildi
                and bulunan is self.aday and self.ilerleme(simdi) >= 1.0):
            self._secildi = True
            return self.aday.ad
        return None
