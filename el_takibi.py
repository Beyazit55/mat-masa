"""Parmak ucu takibi (temassız seçim profili için).

MediaPipe Hand Landmarker ile işaret parmağı ucunu bulur. Kalem tutamayan
öğrenci parmağını bir hedefin üzerinde bekleterek seçim yapar
(bkz. bekletme.py).

MediaPipe isteğe bağlıdır: kurulu değilse yalnızca bu özellik kapanır.
    pip install mediapipe
Model dosyası (yaklaşık 8 MB) ilk çalıştırmada otomatik indirilir.
"""
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np

MODEL_ADRESI = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)
MODEL_YOLU = Path(__file__).resolve().parent / "modeller" / "hand_landmarker.task"
ISARET_PARMAGI_UCU = 8  # MediaPipe el noktası numarası


def model_hazirla():
    if MODEL_YOLU.exists():
        return MODEL_YOLU
    MODEL_YOLU.parent.mkdir(exist_ok=True)
    print(f"El modeli indiriliyor: {MODEL_ADRESI}")
    urllib.request.urlretrieve(MODEL_ADRESI, MODEL_YOLU)
    return MODEL_YOLU


class ParmakTakibi:
    def __init__(self, homografi=None):
        try:
            import mediapipe as mp
            from mediapipe.tasks.python import BaseOptions, vision
        except ImportError as hata:
            raise ImportError("Parmak takibi için: pip install mediapipe") from hata
        secenekler = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(model_hazirla())),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._mp = mp
        self._model = vision.HandLandmarker.create_from_options(secenekler)
        self._baslangic = time.monotonic()
        self._son_ms = -1
        self.H = np.eye(3) if homografi is None else homografi

    def parmak_ucu(self, kare):
        """İşaret parmağı ucunu masa koordinatında döndürür; el yoksa None."""
        y, g = kare.shape[:2]
        rgb = cv2.cvtColor(kare, cv2.COLOR_BGR2RGB)
        goruntu = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=rgb)
        # VIDEO modu artan zaman damgası ister
        ms = max(int((time.monotonic() - self._baslangic) * 1000), self._son_ms + 1)
        self._son_ms = ms
        sonuc = self._model.detect_for_video(goruntu, ms)
        if not sonuc.hand_landmarks:
            return None
        uc = sonuc.hand_landmarks[0][ISARET_PARMAGI_UCU]
        return normalize_noktayi_masaya(uc.x, uc.y, g, y, self.H)

    def kapat(self):
        self._model.close()


def normalize_noktayi_masaya(nx, ny, genislik, yukseklik, H):
    """MediaPipe'ın 0-1 aralığındaki koordinatını masa koordinatına çevirir."""
    p = np.array([[[nx * genislik, ny * yukseklik]]], np.float64)
    return cv2.perspectiveTransform(p, H).reshape(2)
