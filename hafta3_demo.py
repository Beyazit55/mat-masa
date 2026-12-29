"""3. hafta teslim ölçütü: üç görev baştan sona, görev motoruyla.

  Görev 1  Eldeli toplama   rakam kartları gerekir
  Görev 2  Çevre ve alan    şekil kartı gerekir (ciktilar/BASKI_DOSYASI.pdf)
  Görev 3  Kesir            kart gerekmez; parçalar masaya yansır
                            (basılı kesir altlığı konursa kâğıt parçalarla)

Kullanım:
    python hafta3_demo.py --onizleme --girdi fare      # webcam + fare
    python hafta3_demo.py --onizleme --girdi parmak
    python hafta3_demo.py --onizleme --girdi isaretci  # KÂĞIT SÜRÜMÜ
    python hafta3_demo.py --onizleme --girdi isaretci --ikiz   # + dijital ikiz
    python hafta3_demo.py --ekran-x 1920 --girdi kalem # projektörle

Tuşlar: 1 2 3 görev seç · n sonraki görev · r görevi yeniden başlat
        o odak ışığı · k yüksek kontrast · + / - ipucu düzeyi · q çıkış
Her oturum oturumlar/ klasörüne CSV olarak kaydedilir.
"""
import argparse
import textwrap
import time

import cv2
import numpy as np

from algilama import IsaretBulucu, kamera_ac
from ayarlar import KAMERA_GENISLIK, KAMERA_YUKSEKLIK
from gorev_motoru import DUZEY_ADLARI, Destek, Girdi, GorevMotoru, Kayit
from gorevler import tum_gorevler
from kalem import KalemTakibi, kalem_ucu_bul
from kalibrasyon import kalibrasyon_yukle
from masa_durumu import MasaDurumu, isaretci_ucu
from sunum import Sunum, sahneyi_ciz, yazi_tr


class Fare:
    def __init__(self, pencere):
        self.konum = None
        self.basili = False
        cv2.setMouseCallback(pencere, self._olay)

    def _olay(self, olay, x, y, *_):
        self.konum = np.array([x, y], float)
        if olay == cv2.EVENT_LBUTTONDOWN:
            self.basili = True
        elif olay == cv2.EVENT_LBUTTONUP:
            self.basili = False


def yonerge_ciz(tuval, metin, ust_bilgi):
    """Yönergeyi masanın üst kenarına, okunaklı bir şerit içinde yazar."""
    satirlar = textwrap.wrap(metin, 70) or [""]
    yuk = 34 * len(satirlar) + 46
    tuval[:yuk] = (tuval[:yuk] * 0.25).astype(np.uint8)
    yazi_tr(tuval, ust_bilgi, (20, 12), (170, 170, 170), 20, ortala=False)
    for i, s in enumerate(satirlar):
        yazi_tr(tuval, s, (20, 40 + 34 * i), (255, 255, 255), 28, ortala=False)


def main():
    ap = argparse.ArgumentParser(description="Mat-Masa 3. hafta demosu")
    ap.add_argument("--onizleme", action="store_true")
    ap.add_argument("--girdi", choices=["kalem", "parmak", "fare", "isaretci"], default="fare")
    ap.add_argument("--kamera", type=int, default=0)
    ap.add_argument("--ekran-x", type=int, default=0)
    ap.add_argument("--gorev", type=int, default=1, choices=[1, 2, 3])
    ap.add_argument("--sabit-duzey", action="store_true", help="Azalan desteği kapat")
    ap.add_argument("--ikiz", action="store_true", help="Masanın durumunu dijital ikize canlı yayınla")
    args = ap.parse_args()
    if args.girdi == "fare" and not args.onizleme:
        ap.error("--girdi fare yalnızca --onizleme ile kullanılabilir")

    H = None if args.onizleme else kalibrasyon_yukle()
    kamera = kamera_ac(args.kamera, KAMERA_GENISLIK, KAMERA_YUKSEKLIK)
    bulucu, masa = IsaretBulucu(), MasaDurumu(H)
    sunum = Sunum(args.onizleme, args.ekran_x)
    kalem = KalemTakibi(H)
    fare = Fare(sunum.pencere) if args.girdi == "fare" else None
    parmak = None
    if args.girdi == "parmak":
        from el_takibi import ParmakTakibi
        parmak = ParmakTakibi(H)

    motor = GorevMotoru(tum_gorevler(), Destek(azalan=not args.sabit_duzey), Kayit())
    motor.sec(args.gorev - 1)
    kontrast = False
    yayin = None
    if args.ikiz:
        from ikiz_yayin import IkizYayini
        yayin = IkizYayini()
        print(f"Dijital ikiz: {yayin.adres}")
    print(f"Oturum kaydı: {motor.kayit.yol}")

    while True:
        tamam, kare = kamera.read()
        if not tamam:
            time.sleep(0.05)
            continue
        t = time.monotonic()
        nesneler = masa.guncelle(bulucu.bul(kare))
        tuval = sunum.tuval(kare)
        h, w = tuval.shape[:2]

        imlec, kalem_olayi = None, None
        if args.girdi == "kalem":
            kalem_olayi = kalem.guncelle(kalem_ucu_bul(kare))
        elif args.girdi == "fare":
            imlec = fare.konum
            kalem_olayi = kalem.guncelle(fare.konum if fare.basili else None)
            if fare.basili:
                imlec = None  # basılıyken kalem gibi davranır
        elif args.girdi == "isaretci":
            imlec = isaretci_ucu(nesneler)
        else:
            imlec = parmak.parmak_ucu(kare)

        cikti = motor.guncelle(Girdi(nesneler, t, imlec, kalem_olayi, w, h))
        if yayin:
            yayin.guncelle(nesneler, cikti, motor, imlec, w, h)
        sahneyi_ciz(tuval, cikti.cizimler, kontrast)
        if imlec is not None:
            cv2.circle(tuval, tuple(int(v) for v in imlec), 10, (0, 140, 255), 2, cv2.LINE_AA)
        d = motor.destek.duzey
        ust = (f"Görev {motor.indeks + 1}: {motor.gorev.ad}   ·   ipucu düzeyi {d} ({DUZEY_ADLARI[d]})"
               f"   ·   odak {'açık' if motor.odak else 'kapalı'}")
        yonerge_ciz(tuval, cikti.yonerge, ust)

        tus = sunum.goster(tuval)
        if tus == ord("q"):
            break
        if tus in (ord("1"), ord("2"), ord("3")):
            motor.sec(tus - ord("1"))
        elif tus == ord("n"):
            motor.sonraki()
        elif tus == ord("r"):
            motor.sec(motor.indeks)
        elif tus == ord("o"):
            motor.odak = not motor.odak
        elif tus == ord("k"):
            kontrast = not kontrast
        elif tus in (ord("+"), ord("=")):
            motor.destek.duzey = min(3, d + 1)
        elif tus == ord("-"):
            motor.destek.duzey = max(0, d - 1)

    if parmak:
        parmak.kapat()
    if yayin:
        yayin.kapat()
    kamera.release()
    cv2.destroyAllWindows()
    print(f"Oturum kaydı: {motor.kayit.yol}")


if __name__ == "__main__":
    main()
