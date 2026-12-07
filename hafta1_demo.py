"""1. hafta teslim ölçütü: masaya konan her kartın çevresine çerçeve yansır.

Ayrıca aynı satıra dizilen rakam kartları sayı olarak okunur ve satırın
yanına yazılır (Görev 1'in temeli).

Kullanım:
    Projektörsüz (webcam ile, ekranda):  python hafta1_demo.py --onizleme
    Projektörle (önce kalibrasyon):      python hafta1_demo.py --ekran-x 1920

Tuşlar: q çıkış · d kamera hata ayıklama penceresi (projektör modunda)
"""
import argparse
import time

import cv2
import numpy as np

from algilama import IsaretBulucu, kamera_ac
from ayarlar import KAMERA_GENISLIK, KAMERA_YUKSEKLIK
from kalibrasyon import kalibrasyon_yukle
from masa_durumu import MasaDurumu, satir_sayisi, satirlara_ayir
from sunum import SARI, YESIL, Sunum, cerceve, yazi


def main():
    ap = argparse.ArgumentParser(description="Mat-Masa 1. hafta demosu")
    ap.add_argument("--onizleme", action="store_true",
                    help="Projektör olmadan, kamera görüntüsü üzerinde çalış")
    ap.add_argument("--kamera", type=int, default=0)
    ap.add_argument("--ekran-x", type=int, default=0)
    args = ap.parse_args()

    H = None if args.onizleme else kalibrasyon_yukle()
    kamera = kamera_ac(args.kamera, KAMERA_GENISLIK, KAMERA_YUKSEKLIK)
    bulucu = IsaretBulucu()
    masa = MasaDurumu(H)
    sunum = Sunum(args.onizleme, args.ekran_x)
    hata_ayikla = False
    onceki = time.time()

    while True:
        tamam, kare = kamera.read()
        if not tamam:
            time.sleep(0.05)
            continue
        isaretler = bulucu.bul(kare)
        nesneler = masa.guncelle(isaretler)
        tuval = sunum.tuval(kare)

        for n in nesneler:
            cerceve(tuval, n.koseler, SARI)

        for satir in satirlara_ayir(nesneler):
            sag = max(satir, key=lambda n: n.merkez[0])
            konum = sag.merkez + np.array([sag.kenar * 1.4, 0])
            yazi(tuval, f"= {satir_sayisi(satir)}", konum, YESIL, 1.4, 3, ortala=False)

        simdi = time.time()
        fps = 1 / max(simdi - onceki, 1e-6)
        onceki = simdi
        if args.onizleme:
            yazi(tuval, f"{len(nesneler)} kart  {fps:.0f} FPS", (20, 30), olcek=0.8, ortala=False)

        tus = sunum.goster(tuval)
        if hata_ayikla:
            kopya = kare.copy()
            for i in isaretler:
                cv2.polylines(kopya, [i.koseler.astype(np.int32)], True, (0, 255, 0), 2)
                yazi(kopya, str(i.kimlik), i.merkez, (0, 255, 0), 0.8)
            cv2.imshow("kamera", kopya)
        if tus == ord("q"):
            break
        if tus == ord("d") and not args.onizleme:
            hata_ayikla = not hata_ayikla
            if not hata_ayikla:
                cv2.destroyWindow("kamera")

    kamera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
