"""Katman 2: Algılama. Kamera karesinde ArUco işaretlerini bulur."""
import math
from dataclasses import dataclass

import cv2
import numpy as np

from ayarlar import sozluk

if not hasattr(cv2, "aruco") or not hasattr(cv2.aruco, "ArucoDetector"):
    raise ImportError(
        "OpenCV 4.8 veya üstü gerekli. Kurulum: pip install -r requirements.txt"
    )


@dataclass
class Isaret:
    """Kamera görüntüsünde bulunan bir ArUco işareti."""

    kimlik: int
    # (4, 2) float32, kamera pikseli. Sıra: sol-üst, sağ-üst, sağ-alt, sol-alt.
    koseler: np.ndarray

    @property
    def merkez(self):
        return self.koseler.mean(axis=0)

    @property
    def aci(self):
        """Kartın üst kenarının yatayla yaptığı açı (derece)."""
        dx, dy = self.koseler[1] - self.koseler[0]
        return math.degrees(math.atan2(dy, dx))


class IsaretBulucu:
    def __init__(self):
        parametreler = cv2.aruco.DetectorParameters()
        # Alt piksel köşe iyileştirme: projeksiyonun kartla tam örtüşmesi için.
        parametreler.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        self._dedektor = cv2.aruco.ArucoDetector(sozluk(), parametreler)

    def bul(self, kare):
        """Karedeki tüm işaretleri Isaret listesi olarak döndürür."""
        gri = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY) if kare.ndim == 3 else kare
        koseler, kimlikler, _ = self._dedektor.detectMarkers(gri)
        if kimlikler is None:
            return []
        return [
            Isaret(int(k), c.reshape(4, 2).astype(np.float32))
            for k, c in zip(kimlikler.flatten(), koseler)
        ]


def kamera_ac(indeks, genislik, yukseklik):
    """Kamerayı açar; açılamazsa anlaşılır bir hata verir."""
    kamera = cv2.VideoCapture(indeks)
    if not kamera.isOpened():
        raise RuntimeError(
            f"{indeks} numaralı kamera açılamadı. Başka bir numara deneyin: --kamera 1"
        )
    kamera.set(cv2.CAP_PROP_FRAME_WIDTH, genislik)
    kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, yukseklik)
    return kamera
