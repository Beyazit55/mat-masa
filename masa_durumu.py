"""Katman 3: Masa durumu.

Algılanan işaretleri masa koordinatında, titreşimsiz bir nesne listesine
çevirir. Masa koordinatı = projektör pikseli (önizleme modunda kamera pikseli).
Görev motoru yalnızca bu katmanı okur, kamerayı bilmez.
"""
from dataclasses import dataclass

import cv2
import numpy as np

from ayarlar import (
    KALIBRASYON_IDLERI,
    KAYIP_KARE_SINIRI,
    SICRAMA_ESIGI,
    YUMUSATMA,
    ISARETCI_ID,
    ISARETCI_UC_MM,
    KUCUK_ISARET_MM,
    kart_tanimi,
)


@dataclass
class Nesne:
    kimlik: int
    tur: str          # "rakam", "sekil", "kesir", "kesir_altlik", "isaretci"
    deger: int
    koseler: np.ndarray  # (4, 2) masa koordinatı

    @property
    def merkez(self):
        return self.koseler.mean(axis=0)

    @property
    def kenar(self):
        """Kartın ortalama kenar uzunluğu (masa pikseli)."""
        return float(np.mean(np.linalg.norm(
            self.koseler - np.roll(self.koseler, 1, axis=0), axis=1)))


class MasaDurumu:
    def __init__(self, homografi=None):
        # Kamera pikseli -> masa koordinatı. None = birim (önizleme modu).
        self.H = np.eye(3) if homografi is None else homografi
        self._izler = {}  # kimlik -> {"koseler": ndarray, "kayip": int}

    def guncelle(self, isaretler):
        gorulen = set()
        for isaret in isaretler:
            if isaret.kimlik in KALIBRASYON_IDLERI or kart_tanimi(isaret.kimlik) is None:
                continue
            yeni = cv2.perspectiveTransform(
                isaret.koseler.reshape(-1, 1, 2).astype(np.float64), self.H
            ).reshape(4, 2)
            iz = self._izler.get(isaret.kimlik)
            if iz is None or np.linalg.norm(yeni.mean(0) - iz["koseler"].mean(0)) > SICRAMA_ESIGI:
                self._izler[isaret.kimlik] = {"koseler": yeni, "kayip": 0}
            else:
                iz["koseler"] = YUMUSATMA * iz["koseler"] + (1 - YUMUSATMA) * yeni
                iz["kayip"] = 0
            gorulen.add(isaret.kimlik)

        for kimlik in list(self._izler):
            if kimlik not in gorulen:
                self._izler[kimlik]["kayip"] += 1
                if self._izler[kimlik]["kayip"] > KAYIP_KARE_SINIRI:
                    del self._izler[kimlik]
        return self.nesneler()

    def nesneler(self):
        sonuc = []
        for kimlik, iz in self._izler.items():
            tur, deger = kart_tanimi(kimlik)
            sonuc.append(Nesne(kimlik, tur, deger, iz["koseler"].copy()))
        return sorted(sonuc, key=lambda n: (n.merkez[1], n.merkez[0]))


def isaretci_ucu(nesneler):
    """Kâğıt işaretçinin ucu (masa koordinatı); işaretçi görünmüyorsa None.

    Uç, işaretin üst kenarı yönünde ISARETCI_UC_MM ileridedir.
    """
    n = next((n for n in nesneler if n.kimlik == ISARETCI_ID), None)
    if n is None:
        return None
    yukari = (n.koseler[0] - n.koseler[3] + n.koseler[1] - n.koseler[2]) / 2
    return n.merkez + yukari * (ISARETCI_UC_MM / KUCUK_ISARET_MM)


def satirlara_ayir(nesneler):
    """Rakam kartlarını satırlara ayırır; her satır soldan sağa sıralıdır.

    İki kart, dikey merkez farkı kart kenarının yarısından azsa aynı satırdadır.
    """
    rakamlar = sorted((n for n in nesneler if n.tur == "rakam"), key=lambda n: n.merkez[1])
    satirlar = []
    for n in rakamlar:
        if satirlar and abs(n.merkez[1] - satirlar[-1][-1].merkez[1]) < n.kenar * 0.5:
            satirlar[-1].append(n)
        else:
            satirlar.append([n])
    return [sorted(s, key=lambda n: n.merkez[0]) for s in satirlar]


def satir_sayisi(satir):
    """Bir satırdaki rakam kartlarını sayıya çevirir: [4, 7] -> 47."""
    return int("".join(str(n.deger) for n in satir)) if satir else None
