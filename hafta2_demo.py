"""2. hafta teslim ölçütü: kartlar + kalem dokunuşu + parmakla seçim.

Masaya üç yuvarlak hedef yansır. Hedef seçmenin üç yolu:
- kalem:  IR kalemin ucunu hedefe bastırmak (anında seçer)
- parmak: işaret parmağını hedefin üzerinde bekletmek (halka dolunca seçer)
- fare:   donanım olmadan deneme. Fareyi hedefin üzerinde bekletmek parmağı,
          sol tuşa basılı tutmak kalemi taklit eder.

Kullanım:
    python hafta2_demo.py --onizleme --girdi fare      # hiçbir donanım gerekmez
    python hafta2_demo.py --onizleme --girdi parmak    # webcam ile
    python hafta2_demo.py --onizleme --girdi kalem     # webcam + kalem
    python hafta2_demo.py --ekran-x 1920 --girdi kalem # projektörle

Tuşlar: q çıkış · m kalem modu ir/renk · d kamera penceresi
"""
import argparse
import time
from collections import deque

import cv2
import numpy as np

from algilama import IsaretBulucu, kamera_ac
from ayarlar import KAMERA_GENISLIK, KAMERA_YUKSEKLIK
from bekletme import BekletmeSecici, Hedef
from kalem import KalemTakibi, kalem_ucu_bul
from kalibrasyon import kalibrasyon_yukle
from masa_durumu import MasaDurumu, satir_sayisi, satirlara_ayir
from sunum import BEYAZ, SARI, TURUNCU, YESIL, Sunum, cerceve, yazi

HEDEFLER = [Hedef("1", (1040, 160), 60), Hedef("2", (1040, 360), 60), Hedef("3", (1040, 560), 60)]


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


def hedefleri_ciz(tuval, secici, secili, simdi):
    for h in HEDEFLER:
        renk = YESIL if h.ad == secili else BEYAZ
        cv2.circle(tuval, h.merkez, int(h.yaricap), renk, 3, cv2.LINE_AA)
        yazi(tuval, h.ad, h.merkez, renk, 1.6, 3)
        if secici.aday is h:
            aci = int(360 * secici.ilerleme(simdi))
            cv2.ellipse(tuval, h.merkez, (int(h.yaricap) + 12,) * 2, -90, 0, aci,
                        TURUNCU, 8, cv2.LINE_AA)


def main():
    ap = argparse.ArgumentParser(description="Mat-Masa 2. hafta demosu")
    ap.add_argument("--onizleme", action="store_true")
    ap.add_argument("--girdi", choices=["kalem", "parmak", "fare"], default="fare")
    ap.add_argument("--kamera", type=int, default=0)
    ap.add_argument("--ekran-x", type=int, default=0)
    ap.add_argument("--bekleme", type=float, default=1.2, help="Bekletme süresi (sn)")
    args = ap.parse_args()
    if args.girdi == "fare" and not args.onizleme:
        ap.error("--girdi fare yalnızca --onizleme ile kullanılabilir")

    H = None if args.onizleme else kalibrasyon_yukle()
    kamera = kamera_ac(args.kamera, KAMERA_GENISLIK, KAMERA_YUKSEKLIK)
    bulucu, masa = IsaretBulucu(), MasaDurumu(H)
    sunum = Sunum(args.onizleme, args.ekran_x)
    kalem = KalemTakibi(H)
    secici = BekletmeSecici(HEDEFLER, sure=args.bekleme)
    fare = Fare(sunum.pencere) if args.girdi == "fare" else None
    parmak = None
    if args.girdi == "parmak":
        from el_takibi import ParmakTakibi
        parmak = ParmakTakibi(H)

    kalem_modu, hata_ayikla = "ir", False
    iz = deque(maxlen=40)
    secili, secim_zamani = None, 0.0

    while True:
        tamam, kare = kamera.read()
        if not tamam:
            time.sleep(0.05)
            continue
        simdi = time.monotonic()
        nesneler = masa.guncelle(bulucu.bul(kare))
        tuval = sunum.tuval(kare)

        # --- Girdi -------------------------------------------------------
        imlec, olay = None, None
        if args.girdi == "kalem":
            olay = kalem.guncelle(kalem_ucu_bul(kare, kalem_modu))
        elif args.girdi == "fare":
            imlec = fare.konum
            olay = kalem.guncelle(fare.konum if fare.basili else None)
            # fare konumu zaten masa koordinatında; kalem.H birim matris
        else:
            imlec = parmak.parmak_ucu(kare)

        if olay is not None:
            if olay.tur == "bas":
                iz.clear()
                isabet = next((h for h in HEDEFLER if h.icinde(olay.konum)), None)
                if isabet:
                    secili, secim_zamani = isabet.ad, simdi
            if olay.tur in ("bas", "surukle"):
                iz.append(olay.konum.astype(int))
        elif not kalem.basili:
            iz.clear()

        if imlec is not None and not kalem.basili:
            ad = secici.guncelle(imlec, simdi)
            if ad:
                secili, secim_zamani = ad, simdi
        else:
            secici.guncelle(None, simdi)

        if secili and simdi - secim_zamani > 2.0:
            secili = None

        # --- Çizim -------------------------------------------------------
        for n in nesneler:
            cerceve(tuval, n.koseler, SARI)
        for satir in satirlara_ayir(nesneler):
            sag = max(satir, key=lambda n: n.merkez[0])
            yazi(tuval, f"= {satir_sayisi(satir)}", sag.merkez + [sag.kenar * 1.4, 0],
                 YESIL, 1.4, 3, ortala=False)
        hedefleri_ciz(tuval, secici, secili, simdi)
        if len(iz) > 1:
            cv2.polylines(tuval, [np.array(iz, np.int32)], False, TURUNCU, 4, cv2.LINE_AA)
        if imlec is not None:
            cv2.circle(tuval, tuple(int(v) for v in imlec), 10, TURUNCU, 2, cv2.LINE_AA)
        if kalem.basili and kalem.konum is not None:
            cv2.circle(tuval, tuple(kalem.konum.astype(int)), 14, TURUNCU, -1, cv2.LINE_AA)
        if secili:
            yazi(tuval, f"Secildi: {secili}", (640, 50), YESIL, 1.4, 3)
        if args.onizleme:
            bilgi = f"girdi: {args.girdi}" + (f" ({kalem_modu})" if args.girdi == "kalem" else "")
            yazi(tuval, bilgi, (20, 700), olcek=0.7, ortala=False)

        tus = sunum.goster(tuval)
        if hata_ayikla:
            kopya = kare.copy()
            uc = kalem_ucu_bul(kare, kalem_modu)
            if uc:
                cv2.circle(kopya, (int(uc[0]), int(uc[1])), 12, (0, 0, 255), 2)
            cv2.imshow("kamera", kopya)
        if tus == ord("q"):
            break
        if tus == ord("m"):
            kalem_modu = "renk" if kalem_modu == "ir" else "ir"
        if tus == ord("d"):
            hata_ayikla = not hata_ayikla
            if not hata_ayikla:
                cv2.destroyWindow("kamera")

    if parmak:
        parmak.kapat()
    kamera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
