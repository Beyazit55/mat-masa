"""IR kalem takibi (Katman 2'nin parçası).

Kalemin ucundaki LED yalnızca masaya bastırılınca yanar. Bu yüzden
"LED görünüyor" = "kalem masaya değiyor" demektir; dokunma donanımda çözülür.

İki algılama modu:
- "ir":   Görüntüdeki en parlak küçük lekeyi arar (IR veya beyaz LED).
- "renk": Belirli renkteki parlak lekeyi arar (ör. yeşil LED). Webcam'in IR
          filtresi kızılötesini çok zayıflatıyorsa yedek plan.
"""
from dataclasses import dataclass

import cv2
import numpy as np

# Leke alanı sınırları (kamera pikseli). LED 50-70 cm yükseklikten
# birkaç piksellik bir nokta olarak görünür; büyük parlak alanlar
# (pencere, projeksiyonun beyaz bölgesi) bu sınırla elenir.
MIN_ALAN, MAX_ALAN = 2, 400
PARLAKLIK_ESIGI = 235
# "renk" modu için HSV aralığı: varsayılan yeşil
RENK_ALT = (45, 80, 200)
RENK_UST = (85, 255, 255)

# Kısa titremelere karşı: LED bu kadar kare görünürse basıldı,
# bu kadar kare kaybolursa bırakıldı sayılır.
BASMA_KARE = 2
BIRAKMA_KARE = 3


def kalem_ucu_bul(kare, mod="ir", maske=None):
    """Kamera karesinde kalem ucunu bulur. (x, y) kamera pikseli veya None.

    maske: aranmayacak bölgeler 0 olan tek kanallı görüntü (isteğe bağlı).
    """
    if mod == "renk":
        hsv = cv2.cvtColor(kare, cv2.COLOR_BGR2HSV)
        ikili = cv2.inRange(hsv, RENK_ALT, RENK_UST)
        parlaklik = hsv[:, :, 2]
    else:
        parlaklik = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY) if kare.ndim == 3 else kare
        _, ikili = cv2.threshold(parlaklik, PARLAKLIK_ESIGI, 255, cv2.THRESH_BINARY)
    if maske is not None:
        ikili = cv2.bitwise_and(ikili, maske)

    sayi, etiketler, istatistik, merkezler = cv2.connectedComponentsWithStats(ikili)
    en_iyi, en_iyi_puan = None, -1.0
    for i in range(1, sayi):
        alan = istatistik[i, cv2.CC_STAT_AREA]
        if not MIN_ALAN <= alan <= MAX_ALAN:
            continue
        g, y = istatistik[i, cv2.CC_STAT_WIDTH], istatistik[i, cv2.CC_STAT_HEIGHT]
        if max(g, y) > 3 * max(1, min(g, y)):  # uzun çizgi: yansıma, LED değil
            continue
        puan = float(parlaklik[etiketler == i].mean())
        if puan > en_iyi_puan:
            en_iyi, en_iyi_puan = merkezler[i], puan
    return None if en_iyi is None else (float(en_iyi[0]), float(en_iyi[1]))


@dataclass
class KalemOlayi:
    tur: str            # "bas", "surukle", "birak"
    konum: np.ndarray   # masa koordinatı


class KalemTakibi:
    """Kare kare kalem ucu konumundan bas / sürükle / bırak olayları üretir."""

    def __init__(self, homografi=None):
        self.H = np.eye(3) if homografi is None else homografi
        self.basili = False
        self.konum = None
        self._gorulen = 0
        self._kayip = 0

    def masaya(self, nokta):
        p = np.array([[nokta]], np.float64)
        return cv2.perspectiveTransform(p, self.H).reshape(2)

    def guncelle(self, kamera_noktasi):
        """kamera_noktasi: kalem_ucu_bul sonucu. KalemOlayi veya None döndürür."""
        if kamera_noktasi is not None:
            self._gorulen += 1
            self._kayip = 0
            yeni = self.masaya(kamera_noktasi)
            self.konum = yeni if self.konum is None else 0.5 * self.konum + 0.5 * yeni
            if not self.basili and self._gorulen >= BASMA_KARE:
                self.basili = True
                return KalemOlayi("bas", self.konum.copy())
            if self.basili:
                return KalemOlayi("surukle", self.konum.copy())
        else:
            self._kayip += 1
            self._gorulen = 0
            if self.basili and self._kayip >= BIRAKMA_KARE:
                self.basili = False
                son = self.konum.copy()
                self.konum = None
                return KalemOlayi("birak", son)
            if not self.basili:
                self.konum = None
        return None
