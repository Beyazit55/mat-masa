"""Kâğıt sürümünün kesilecek sayfalarını gerçek ölçüde (A4 PDF) üretir.

    pip install reportlab pypdf
    python ciktilar/uret.py

Ölçüler ayarlar.py'den gelir; yazılımla basılı parçalar hep aynı kalır.
Formlar ve belgeler hazır PDF'tir, bu betik onlara dokunmaz.
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from reportlab.lib.colors import Color, black, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR.parent))
from ayarlar import (  # noqa: E402
    BASKI_KART_MM, BASKI_KOPYA_SAYISI, ISARETCI_ID, ISARETCI_UC_MM, KESIR_ALTLIK, KESIR_ISARET_UZAKLIK_MM, KESIR_KARTLARI,
    KESIR_R_MM, KUCUK_ISARET_MM, OLCUM_ARALIK_MM, OLCUM_IDLERI, SEKIL_ISARET_CM, SEKILLER, sozluk)

G, Y = 210.0, 297.0
GRI, ACIK = Color(.45, .45, .45), Color(.72, .72, .72)
FONTLAR = [("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
           ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
           ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf")]


def font_yukle():
    for normal, kalin in FONTLAR:
        if Path(normal).exists() and Path(kalin).exists():
            pdfmetrics.registerFont(TTFont("N", normal))
            pdfmetrics.registerFont(TTFont("K", kalin))
            return
    raise SystemExit("Türkçe yazı tipi bulunamadı (DejaVu Sans veya Arial gerekli).")


class Sayfa:
    """Milimetreyle, sol üst köşeden çizim yapan ince katman."""

    def __init__(self, yol, baslik):
        self.c = canvas.Canvas(str(yol), pagesize=A4)
        self.c.setTitle(baslik)
        self.c.setAuthor("Mat-Masa")

    def cizgi(self, x1, y1, x2, y2, kal=.3, renk=black, kesik=None):
        self.c.setStrokeColor(renk)
        self.c.setLineWidth(kal * mm)
        self.c.setDash(*([[v * mm for v in kesik]] if kesik else [[]]))
        self.c.line(x1 * mm, (Y - y1) * mm, x2 * mm, (Y - y2) * mm)
        self.c.setDash([])

    def cokgen(self, p, kal=.4, renk=black, dolgu=None, kesik=None):
        yol = self.c.beginPath()
        for i, (x, y) in enumerate(p):
            (yol.lineTo if i else yol.moveTo)(x * mm, (Y - y) * mm)
        yol.close()
        self.c.setStrokeColor(renk)
        self.c.setLineWidth(kal * mm)
        self.c.setLineJoin(1)
        self.c.setDash(*([[v * mm for v in kesik]] if kesik else [[]]))
        if dolgu is not None:
            self.c.setFillColor(dolgu)
        self.c.drawPath(yol, stroke=1 if kal else 0, fill=0 if dolgu is None else 1)
        self.c.setDash([])

    def kutu(self, x, y, g, h, **k):
        self.cokgen([(x, y), (x + g, y), (x + g, y + h), (x, y + h)], **k)

    def yazi(self, metin, x, y, boyut=11, kalin=False, renk=black, hiza="orta"):
        """(x, y): yazının taban çizgisi."""
        self.c.setFillColor(renk)
        self.c.setFont("K" if kalin else "N", boyut)
        {"orta": self.c.drawCentredString, "sol": self.c.drawString, "sag": self.c.drawRightString}[hiza](
            x * mm, (Y - y) * mm, metin)

    def isaret(self, kimlik, mx, my, kenar, don=0):
        """Merkezi (mx, my) olan ArUco işareti; vektörel, her yazıcıda keskin. don: saat yönünde çeyrek tur."""
        bit = np.rot90(cv2.aruco.generateImageMarker(sozluk(), kimlik, 6), -don)
        h, x0, y0 = kenar / 6, mx - kenar / 2, my - kenar / 2
        self.kutu(x0, y0, kenar, kenar, kal=0, dolgu=black)
        for r in range(6):
            for s in range(6):
                if bit[r, s]:
                    # Komşu beyaz hücrelerin arasında ince siyah çizgi kalmasın
                    g = h * (2 if s < 5 and bit[r, s + 1] else 1)
                    d = h * (2 if r < 5 and bit[r + 1, s] else 1)
                    self.kutu(x0 + s * h, y0 + r * h, g, h, kal=0, dolgu=white)
                    self.kutu(x0 + s * h, y0 + r * h, h, d, kal=0, dolgu=white)

    def alt_bilgi(self, metin):
        """Sayfa altı: 5 cm'lik kontrol cetveli ve kısa yönerge."""
        y = 288
        self.cizgi(10, y, 60, y, .4)
        for i in range(6):
            self.cizgi(10 + 10 * i, y - 2, 10 + 10 * i, y + 2, .3)
        self.yazi("Bu çizgi cetvelle tam 5 cm olmalı", 63, y + 1.1, 7.5, renk=GRI, hiza="sol")
        self.yazi(metin, 200, y + 1.1, 7.5, renk=GRI, hiza="sag")

    def bitir(self):
        self.c.showPage()

    def kaydet(self):
        self.c.save()


def dilim(x, y, r, a0, a1, n=60):
    a = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return [(x, y)] + [(x + r * math.cos(v), y + r * math.sin(v)) for v in a]


def rakam_kartlari(yol):
    s = Sayfa(yol, "Rakam kartları")
    (kg, kh), kenar = BASKI_KART_MM, KUCUK_ISARET_MM
    x0, y0 = (G - 5 * kg) / 2, 8
    kartlar = [(k * 10 + r, r) for r in range(10) for k in range(BASKI_KOPYA_SAYISI)]
    for j, (kimlik, rakam) in enumerate(kartlar):
        x, y = x0 + (j % 5) * kg, y0 + (j // 5) * kh
        s.kutu(x, y, kg, kh, kal=.2, renk=ACIK)
        s.isaret(kimlik, x + kg / 2, y + 4 + kenar / 2, kenar)
        s.yazi(str(rakam), x + kg / 2, y + 43.5, 24, kalin=True)
        s.yazi(f"#{kimlik}", x + 2, y + 43, 6, renk=GRI, hiza="sol")
    s.alt_bilgi("Mukavvaya yapıştırın, gri çizgilerden kesin")
    s.bitir()
    s.kaydet()


def sekil_kartlari(yol):
    """Üç şekil tek sayfada, gerçek ölçüde; dikdörtgen yer kazanmak için 90° döndürülür."""
    s = Sayfa(yol, "Şekil kartları")
    for kimlik, mx, my, don, yx, yy in [(60, 60, 58, 0, 60, 104), (61, 146, 68, 1, 146, 124), (62, 65, 214, 0, 100, 250)]:
        ad, cm = SEKILLER[kimlik]
        p = [(-y, x) if don else (x, y) for x, y in cm]
        s.cokgen([(mx + 10 * x, my + 10 * y) for x, y in p], kal=.5)
        s.isaret(kimlik, mx, my, SEKIL_ISARET_CM * 10, don)
        s.yazi(f"{ad} · #{kimlik}", yx, yy, 8, renk=GRI)
    s.alt_bilgi("Mukavvaya yapıştırın, siyah çizgilerden kesin")
    s.bitir()
    s.kaydet()


def kesir_seti(yol):
    s = Sayfa(yol, "Kesir seti")
    R, cx, cy = KESIR_R_MM, 75, 74
    # Altlık
    s.kutu(7, 6, 172, 136, kal=.3, renk=GRI, kesik=(1, 1.5))
    for a0, a1, ad in [(-90, 90, "1/2"), (90, 180, "1/4"), (180, 270, "1/4")]:
        s.cokgen(dilim(cx, cy, R, a0, a1), kal=.5, renk=GRI, kesik=(3, 2))
        o = math.radians((a0 + a1) / 2)
        s.yazi(ad, cx + 35 * math.cos(o), cy + 35 * math.sin(o) + 4, 26, kalin=True, renk=ACIK)
    for kimlik, (x, y) in KESIR_ALTLIK.items():
        s.isaret(kimlik, cx + x, cy + y, KUCUK_ISARET_MM)
    s.yazi("1/2 + 1/4", cx + 85, 68, 13, kalin=True)
    s.yazi("+ 1/4 = ?", cx + 85, 75, 13, kalin=True)
    s.yazi("altlık: içini kesmeyin", cx + 85, 84, 7, renk=GRI)

    def parca(kimlik, ux, uy, yon, dx, dy, boyut):
        """Ucu (ux, uy) olan dilim; yon = eksen açısı (0 sağ, 90 aşağı). 1 mm küçük basılır ki yuvaya otursun."""
        ad = KESIR_KARTLARI[kimlik]
        yari = {"1/2": 90, "1/4": 45, "1/3": 60}[ad]
        s.cokgen(dilim(ux, uy, R - 1, yon - yari, yon + yari), kal=.5)
        o, d = math.radians(yon), KESIR_ISARET_UZAKLIK_MM
        x, y = ux + d * math.cos(o), uy + d * math.sin(o)
        s.isaret(kimlik, x, y, KUCUK_ISARET_MM)
        s.yazi(ad, x + dx, y + dy, boyut, kalin=True)

    parca(70, 71, 211, -90, 26, 4, 20)
    parca(71, 137.5, 211, -45, 25, 15, 14)
    parca(73, 63, 281, -90, 25, 4, 18)
    parca(72, 125, 281, -45, 25, 15, 14)
    s.alt_bilgi("Mukavvaya yapıştırın; altlığı noktalı, parçaları siyah çizgiden kesin")
    s.bitir()
    s.kaydet()


def altlik_ve_isaretci(yol):
    s = Sayfa(yol, "İşlem altlığı ve kâğıt işaretçi")
    kg, kh, x0, y0 = 42, 48, 17, 30
    s.kutu(6, 6, 142, 190, kal=.3, renk=GRI, kesik=(1, 1.5))
    s.yazi("ELDELİ TOPLAMA", 77, 13, 11, kalin=True)
    for j, ad in enumerate(["YÜZLER", "ONLAR", "BİRLER"]):
        x = x0 + j * kg + kg / 2
        s.yazi(ad, x, 19, 9, kalin=True)
        if j < 2:
            s.c.setStrokeColor(GRI)
            s.c.setLineWidth(.3 * mm)
            s.c.circle(x * mm, (Y - 25) * mm, 4 * mm)
            s.yazi("elde", x + 9, 26, 6.5, renk=GRI)
    for r in range(3):
        for j in range(3):
            s.kutu(x0 + j * kg, y0 + r * kh, kg, kh, kal=.3, renk=ACIK, kesik=(2, 2) if r < 2 else None)
    s.cizgi(x0 - 4, y0 + 2 * kh, x0 + 3 * kg + 2, y0 + 2 * kh, 1.1)
    s.yazi("+", 12, y0 + 1.5 * kh + 3, 20, kalin=True)
    s.yazi("SONUÇ", x0 + 1.5 * kg, y0 + 3 * kh + 6, 9, kalin=True)
    s.yazi("Kartları kutuların ortasına, düz koyun. Sonuç birlerden başlar.", 77, y0 + 3 * kh + 13, 8, renk=GRI)

    # İşaretçi: ucu, işaretin merkezinden ISARETCI_UC_MM ileride
    x, my, g = 178, 104, 21
    uc = my - ISARETCI_UC_MM
    s.cokgen([(x, uc), (x + 7, uc + 16), (x + 7, my - 34), (x + g, my - 22), (x + g, my + 22),
              (x + 12, my + 34), (x + 12, my + 150), (x - 12, my + 150), (x - 12, my + 34),
              (x - g, my + 22), (x - g, my - 22), (x - 7, my - 34), (x - 7, uc + 16)], kal=.5)
    s.isaret(ISARETCI_ID, x, my, KUCUK_ISARET_MM)
    s.yazi("uç", x, uc + 22, 8, renk=GRI)
    s.yazi("buradan tut", x, my + 95, 9, renk=GRI)
    s.yazi("KÂĞIT İŞARETÇİ", 150, 226, 9, kalin=True, hiza="sag")
    s.yazi("İşareti elinizle kapatmayın.", 150, 232, 8, renk=GRI, hiza="sag")
    s.alt_bilgi("Mukavvaya yapıştırın; altlığı noktalı, işaretçiyi siyah çizgiden kesin")
    s.bitir()
    s.kaydet()


def koli_standi(yol):
    s = Sayfa(yol, "Koli kamera standı")
    s.yazi("KOLİ KAMERA STANDI · delik şablonu", G / 2, 14, 12, kalin=True)
    s.yazi("Bu sayfayı kolinin ÜST yüzüne, ortasına yapıştırın. Gri dikdörtgeni kesip çıkarın.", G / 2, 22, 9.5)
    mx, my = G / 2, 118
    s.cizgi(mx, 32, mx, 212, .2, ACIK, (3, 2))
    s.cizgi(20, my, 190, my, .2, ACIK, (3, 2))
    s.kutu(mx - 22, my - 15, 44, 30, kal=.8, dolgu=Color(.88, .88, .88))
    s.yazi("KESİN: 44 × 30 mm", mx, my - 2, 9, kalin=True)
    s.yazi("mercek buradan bakar", mx, my + 4, 8)
    s.kutu(mx - 55, my - 32, 110, 64, kal=.4, renk=GRI, kesik=(2, 2))
    s.yazi("webcam'in oturacağı alan (110 × 64 mm)", mx, my + 38, 8, renk=GRI)
    for x in (mx - 70, mx + 62):
        for y in (my - 20, my + 14):
            s.kutu(x, y, 8, 3, kal=.5)
    s.yazi("bant veya lastik yarığı", mx - 66, my + 24, 7, renk=GRI)
    s.yazi("bant veya lastik yarığı", mx + 66, my + 24, 7, renk=GRI)
    s.yazi("▲ KOLİNİN ARKASI ▲", mx, 38, 9, kalin=True)
    s.yazi("▼ AÇIK ÖN YÜZ (öğrenci tarafı) ▼", mx, 208, 9, kalin=True)
    s.yazi("Webcam'in altı bu yöne gelsin; görüntü ters çıkarsa kamerayı 180° çevirin.", mx, 222, 8.5, renk=GRI)
    s.alt_bilgi("Maket bıçağını bir yetişkin kullansın")
    s.bitir()

    s.yazi("KOLİ KAMERA STANDI · yapılışı", G / 2, 14, 12, kalin=True)
    # Eğik izdüşümle koli
    ox, oy, g, h, dx, dy = 42, 124, 92, 82, 34, -24
    on = [(ox, oy), (ox + g, oy), (ox + g, oy - h), (ox, oy - h)]
    ark = [(x + dx, y + dy) for x, y in on]
    kr = Color(.95, .93, .89)
    s.cokgen([on[0], on[1], ark[1], ark[0]], dolgu=white, kal=.4)
    s.cokgen(ark, dolgu=kr, kal=.4)
    s.cokgen([on[0], ark[0], ark[3], on[3]], dolgu=Color(.9, .87, .82), kal=.4)
    s.cokgen([on[1], ark[1], ark[2], on[2]], kal=.4)
    s.cokgen([on[3], on[2], ark[2], ark[3]], dolgu=Color(.85, .81, .74), kal=.5)
    s.cizgi(*on[0], *on[3], .7)
    s.cizgi(*on[1], *on[2], .7)
    kx, ky = ox + g / 2 + dx / 2, oy - h + dy / 2
    s.kutu(kx - 8, ky - 8, 16, 8, kal=.4, dolgu=Color(.2, .2, .2))
    m = [(ox + 24, oy - 4), (ox + 62, oy - 4), (ox + 78, oy - 19), (ox + 40, oy - 19)]
    for p in m:
        s.cizgi(kx, ky, *p, .25, Color(.85, .55, .1), (2, 1.5))
    s.cokgen(m, dolgu=white, kal=.4)
    s.yazi("altlık", ox + 51, oy - 10, 7.5)
    s.cizgi(ox - 10, oy, ox - 10, oy - h, .3)
    s.yazi("50", ox - 19, oy - h / 2 - 1, 12, kalin=True)
    s.yazi("cm", ox - 19, oy - h / 2 + 4, 8)
    s.cizgi(ox, oy + 6, ox + g, oy + 6, .3)
    s.yazi("en az 45 cm", ox + g / 2, oy + 12, 9, kalin=True)
    s.yazi("en az 35 cm", ox + g + dx - 2, oy - 6, 9, kalin=True, hiza="sol")
    s.yazi("webcam", kx + 12, ky - 4, 9, hiza="sol")
    y = 152
    for no, t in enumerate([
            ["Yaklaşık 50 cm yüksekliğinde, tabanı en az 45 × 35 cm bir koli bulun."],
            ["Ön yüzü tamamen kesip çıkarın. İki yan yüze ışık girsin diye birer büyük pencere", "açın; köşelerde 5 cm kenar bırakın ki koli dik dursun."],
            ["Delik şablonunu üst yüzün ortasına yapıştırıp 44 × 30 mm'lik deliği kesin."],
            ["Webcam'i mercek deliğe gelecek şekilde yatırın, bant veya lastikle sabitleyin."],
            ["Altlığı kolinin içine, tam merceğin altına bantlayın. Üst kenarı kolinin arkasına baksın."],
            ["python hafta3_demo.py --onizleme --girdi isaretci  komutunu çalıştırın. Altlığın dört", "köşesi de görüntüde olmalı. Sığmıyorsa kolinin altına kitap koyup yükseltin."],
            ["Koliyi masaya bantlayın. Kaydıysa altlığı yeniden ortalayın."]], 1):
        s.yazi(f"{no}", 22, y, 11, kalin=True, hiza="sol")
        for satir in t:
            s.yazi(satir, 30, y, 9.5, hiza="sol")
            y += 6
        y += 3
    s.yazi("50 cm, 60° yatay görüş açılı bir webcam içindir. Dar açılı kamerada daha yükseğe çıkın;", 22, y + 3, 8.5, renk=GRI, hiza="sol")
    s.yazi("doğru yüksekliği dijital ikizde kendi kameranızın açısıyla deneyebilirsiniz.", 22, y + 8, 8.5, renk=GRI, hiza="sol")
    s.alt_bilgi("Yapılış yönergesi; kesmeyin")
    s.bitir()
    s.kaydet()


def olcum_sayfasi(yol):
    s = Sayfa(yol, "Ölçüm sayfası")
    s.yazi("ÖLÇÜM SAYFASI · olcum.py için", G / 2, 14, 12, kalin=True)
    s.yazi("Kesmeyin, buruşturmayın. Mukavvaya yapıştırıp kameraya düz gösterin.", G / 2, 21, 9)
    ax, ay = OLCUM_ARALIK_MM
    x0, y0 = G / 2 - ax, 52
    for i, k in enumerate(OLCUM_IDLERI):
        s.isaret(k, x0 + (i % 3) * ax, y0 + (i // 3) * ay, KUCUK_ISARET_MM)
        s.yazi(f"#{k}", x0 + (i % 3) * ax, y0 + (i // 3) * ay + 20, 7, renk=GRI)
    s.alt_bilgi("İşaret merkezleri arası 60 mm (yatay) ve 62 mm (dikey)")
    s.bitir()
    s.kaydet()


SAYFALAR = [("01_rakam_kartlari", rakam_kartlari), ("02_islem_altligi_ve_isaretci", altlik_ve_isaretci),
            ("03_kesir_seti", kesir_seti), ("04_sekil_kartlari", sekil_kartlari), ("05_olcum_sayfasi", olcum_sayfasi),
            ("06_koli_kamera_standi", koli_standi)]
BASKI = 5        # bilgisayar kamerasıyla kullanım için ilk beşi yeter


def birlestir(dosyalar, hedef):
    from pypdf import PdfWriter
    w = PdfWriter()
    for p in dosyalar:
        w.append(str(p))
    w.write(str(KLASOR / hedef))
    print(f"{hedef} ({len(w.pages)} sayfa)")


def main():
    font_yukle()
    yollar = [KLASOR / "1_kesilecekler" / f"{ad}.pdf" for ad, _ in SAYFALAR]
    for yol, (_, f) in zip(yollar, SAYFALAR):
        f(yol)
        print(yol.relative_to(KLASOR))
    birlestir(yollar[:BASKI], "BASKI_DOSYASI.pdf")
    birlestir(yollar + sorted((KLASOR / "2_formlar").glob("*.pdf")), "HEPSI_TEK_DOSYA.pdf")


if __name__ == "__main__":
    main()
