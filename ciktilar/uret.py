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
from reportlab.lib.colors import Color, black, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR.parent))
from ayarlar import (  # noqa: E402
    ISARETCI_ID, ISARETCI_UC_MM, KESIR_ALTLIK, KESIR_ISARET_UZAKLIK_MM, KESIR_KARTLARI, KESIR_R_MM,
    KUCUK_ISARET_MM, OLCUM_ARALIK_MM, OLCUM_IDLERI, RAKAM_KOPYA_SAYISI, SEKIL_ISARET_CM, SEKILLER, sozluk)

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

    def isaret(self, kimlik, mx, my, kenar):
        """Merkezi (mx, my) olan ArUco işareti; vektörel, her yazıcıda keskin."""
        bit = cv2.aruco.generateImageMarker(sozluk(), kimlik, 6)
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
    kg, kh, kenar = 60, 66, 40
    x0, y0 = (G - 3 * kg) / 2, 12
    kartlar = [(k * 10 + r, r) for r in range(10) for k in range(RAKAM_KOPYA_SAYISI)]
    for i in range(0, len(kartlar), 12):
        for j, (kimlik, rakam) in enumerate(kartlar[i:i + 12]):
            x, y = x0 + (j % 3) * kg, y0 + (j // 3) * kh
            s.kutu(x, y, kg, kh, kal=.2, renk=ACIK)
            s.isaret(kimlik, x + kg / 2, y + 5 + kenar / 2, kenar)
            s.yazi(str(rakam), x + kg / 2, y + 61.5, 44, kalin=True)
            s.yazi(f"#{kimlik}", x + 3, y + 63, 7, renk=GRI, hiza="sol")
        s.alt_bilgi("Gri çizgilerden kesin, mukavvaya yapıştırın")
        s.bitir()
    s.kaydet()


def sekil_kartlari(yol):
    s = Sayfa(yol, "Şekil kartları")
    for kimlik, (ad, cm) in SEKILLER.items():
        xs, ys = [p[0] * 10 for p in cm], [p[1] * 10 for p in cm]
        mx, my = G / 2 - (min(xs) + max(xs)) / 2, 130 - (min(ys) + max(ys)) / 2
        s.yazi(ad.replace("i", "İ").upper(), G / 2, 28, 20, kalin=True)
        s.yazi(f"Görev 2 · işaret #{kimlik}", G / 2, 36, 10, renk=GRI)
        s.cokgen([(mx + x, my + y) for x, y in zip(xs, ys)], kal=.6)
        s.isaret(kimlik, mx, my, SEKIL_ISARET_CM * 10)
        s.alt_bilgi("Kalın çizgiden kesin, mukavvaya yapıştırın")
        s.bitir()
    s.kaydet()


def kesir_seti(yol):
    s = Sayfa(yol, "Kesir seti")
    R = KESIR_R_MM
    # 1) Altlık
    cx, cy = G / 2, 112
    s.yazi("KESİR ALTLIĞI · kesmeyin", G / 2, 14, 12, kalin=True)
    for a0, a1, ad in [(-90, 90, "1/2"), (90, 180, "1/4"), (180, 270, "1/4")]:
        s.cokgen(dilim(cx, cy, R, a0, a1), kal=.5, renk=GRI, kesik=(3, 2))
        o = math.radians((a0 + a1) / 2)
        s.yazi(ad, cx + 48 * math.cos(o), cy + 48 * math.sin(o) + 5, 34, kalin=True, renk=ACIK)
    for kimlik, (x, y) in KESIR_ALTLIK.items():
        s.isaret(kimlik, cx + x, cy + y, KUCUK_ISARET_MM)
    s.yazi("1/2 + 1/4 + 1/4 = ?", G / 2, cy + 135 - 3, 20, kalin=True)
    s.yazi("Parçaları boşluklara yerleştir", G / 2, cy + 135 + 7, 11, renk=GRI)
    s.alt_bilgi("İki köşe işaretinin üstünü kapatmayın")
    s.bitir()

    def parca(kimlik, ux, uy, yon):
        """Ucu (ux, uy) olan dilim; yon = eksen açısı (0 sağ, 90 aşağı). 1 mm küçük basılır ki yuvaya otursun."""
        ad = KESIR_KARTLARI[kimlik]
        yari = {"1/2": 90, "1/4": 45, "1/3": 60}[ad]
        s.cokgen(dilim(ux, uy, R - 1, yon - yari, yon + yari), kal=.5)
        o, d = math.radians(yon), KESIR_ISARET_UZAKLIK_MM
        x, y = ux + d * math.cos(o), uy + d * math.sin(o)
        s.isaret(kimlik, x, y, KUCUK_ISARET_MM)
        return x, y, ad

    s.yazi("KESİR PARÇALARI", G / 2, 14, 12, kalin=True)
    x, y, ad = parca(70, G / 2, 112, -90)
    s.yazi(ad, x + 34, y + 5, 26, kalin=True)
    for kimlik, ux in ((71, 12), (72, 108)):
        x, y, ad = parca(kimlik, ux, 222, -45)
        s.yazi(ad, x + 25, y + 13, 20, kalin=True)
    s.alt_bilgi("Siyah çizgiden kesin, mukavvaya yapıştırın")
    s.bitir()
    s.yazi("KESİR PARÇASI · uymayan parça", G / 2, 14, 12, kalin=True)
    x, y, ad = parca(73, G / 2, 120, -90)
    s.yazi(ad, x + 31, y + 5, 24, kalin=True)
    s.yazi("Bu parça hiçbir boşluğa uymaz; öğrencinin karşılaştırma yapması için setin içindedir.", G / 2, 134, 9, renk=GRI)
    s.alt_bilgi("Siyah çizgiden kesin, mukavvaya yapıştırın")
    s.bitir()
    s.kaydet()


def islem_altligi(yol):
    s = Sayfa(yol, "İşlem altlığı")
    kg, kh, x0, y0 = 62, 72, 12, 34
    s.yazi("ELDELİ TOPLAMA", G / 2, 14, 13, kalin=True)
    for j, ad in enumerate(["YÜZLER", "ONLAR", "BİRLER"]):
        x = x0 + j * kg + kg / 2
        s.yazi(ad, x, 21, 10, kalin=True)
        if j < 2:
            s.c.setStrokeColor(GRI)
            s.c.setLineWidth(.3 * mm)
            s.c.circle(x * mm, (Y - 28) * mm, 4.5 * mm)
            s.yazi("elde", x + 11, 29, 7, renk=GRI)
    for r in range(3):
        for j in range(3):
            s.kutu(x0 + j * kg, y0 + r * kh, kg, kh, kal=.3, renk=ACIK, kesik=(2, 2) if r < 2 else None)
    s.cizgi(x0 - 4, y0 + 2 * kh, x0 + 3 * kg + 4, y0 + 2 * kh, 1.2)
    s.yazi("+", 8.8, y0 + 1.5 * kh + 3, 20, kalin=True)   # yazıcıların basamadığı 5 mm kenarın içinde kalsın
    s.yazi("SONUÇ", x0 + 1.5 * kg, y0 + 3 * kh + 8, 10, kalin=True)
    s.yazi("Kartları kutuların ortasına, düz koyun. Sonuç birler basamağından başlar.", G / 2, y0 + 3 * kh + 15, 9, renk=GRI)
    s.alt_bilgi("Kesmeyin; mukavvaya yapıştırın")
    s.bitir()
    s.kaydet()


def isaretci(yol):
    s = Sayfa(yol, "Kâğıt işaretçi")
    s.yazi("KÂĞIT İŞARETÇİ · IR kalemin yerine", G / 2, 14, 12, kalin=True)
    for x in (62, 148):
        my, g = 122, 21
        uc = my - ISARETCI_UC_MM
        s.cokgen([(x, uc), (x + 7, uc + 16), (x + 7, my - 34), (x + g, my - 22), (x + g, my + 22),
                  (x + 12, my + 34), (x + 12, my + 150), (x - 12, my + 150), (x - 12, my + 34),
                  (x - g, my + 22), (x - g, my - 22), (x - 7, my - 34), (x - 7, uc + 16)], kal=.5)
        s.isaret(ISARETCI_ID, x, my, KUCUK_ISARET_MM)
        s.yazi("uç", x, uc + 22, 8, renk=GRI)
        s.yazi("buradan tut", x, my + 95, 9, renk=GRI)
    s.yazi("İkisi aynıdır, biri yedek. İşareti elinizle", G / 2, 277, 8.5, renk=GRI)
    s.yazi("kapatmayın. Aynı anda yalnız birini kullanın.", G / 2, 281.5, 8.5, renk=GRI)
    s.alt_bilgi("Çift kat mukavvaya yapıştırıp kesin")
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


# Bilgisayar kamerasıyla kullanım için gerekenler: (dosya, ad, ne yapılacak)
BASKI = [("1_kesilecekler/01_rakam_kartlari", "Rakam kartları (40 kart)", "Mukavvaya yapıştır, gri çizgiden kes"),
         ("1_kesilecekler/04_islem_altligi", "İşlem altlığı", "Mukavvaya yapıştır, kesme"),
         ("1_kesilecekler/03_kesir_seti", "Kesir seti", "İlk sayfa altlık, kesme; öbür ikisini kes"),
         ("1_kesilecekler/02_sekil_kartlari", "Kare, dikdörtgen, dik üçgen", "Kalın çizgiden kes"),
         ("1_kesilecekler/05_kagit_isaretci", "Kâğıt işaretçi (2 adet)", "Mukavvaya yapıştır, kes"),
         ("1_kesilecekler/07_olcum_sayfasi", "Ölçüm sayfası", "Mukavvaya yapıştır, kesme"),
         ("2_formlar/01_olcum_kayit_formu", "Ölçüm kayıt formu", "Ölçerken elle doldur")]


def kapak(yol, satirlar, toplam):
    """Baskı dosyasının ilk sayfası: ayarlar, sayfa listesi, ilk deneme."""
    s = Sayfa(yol, "Mat-Masa baskı dosyası")
    s.yazi("Mat-Masa baskı dosyası", 15, 24, 20, kalin=True, hiza="sol")
    s.yazi(f"{toplam} sayfa · A4 · siyah beyaz", 15, 32, 11, renk=GRI, hiza="sol")

    def bolum(baslik, y):
        s.yazi(baslik, 15, y, 13, kalin=True, hiza="sol")

    def maddeler(liste, y, no=False):
        for i, m in enumerate(liste, 1):
            s.yazi(f"{i}." if no else "•", 17, y, 11, hiza="sol")
            s.yazi(m, 24, y, 11, hiza="sol")
            y += 7.5
        return y

    bolum("Yazdırma ayarları", 46)
    y = maddeler(["Kâğıt: A4, mat. Parlak veya fotoğraf kâğıdı kullanmayın.",
                  "Ölçek: %100 ya da \"Gerçek boyut\". \"Sayfaya sığdır\" kapalı olsun.",
                  "Tek yüze basın. Mürekkep tasarrufu kapalı olsun; siyahlar koyu çıkmalı.",
                  "Bu sayfanın altındaki çizgiyi cetvelle ölçün: 5 cm olmalı."], 54)
    y += 7
    bolum("Sayfalar", y)
    y += 4
    for a, b, c, kalin in [("Sayfa", "Ne", "Ne yapılacak", True)] + [(*t, False) for t in satirlar]:
        s.kutu(15, y, 180, 9, kal=.2, renk=GRI, dolgu=Color(.93, .93, .93) if kalin else None)
        s.yazi(a, 18, y + 6.1, 10, kalin=kalin, hiza="sol")
        s.yazi(b, 38, y + 6.1, 10, kalin=kalin, hiza="sol")
        s.yazi(c, 103, y + 6.1, 10, kalin=kalin, hiza="sol")
        y += 9
    y += 11
    bolum("Keserken", y)
    y = maddeler(["Siyah karenin çevresindeki beyaz boşluğu kesmeyin; kamera kareyi onunla bulur.",
                  "Siyah karelerin üstüne yazı yazmayın, bant yapıştırmayın."], y + 8)
    y += 7
    bolum("İlk deneme", y)
    maddeler(["GitHub'dan projeyi indirin, ikiz/index.html dosyasını Chrome ile açın.",
              "\"Kameradan canlı\" ve \"Kamerayı aç\" düğmelerine basın, izin verin.",
              "Bir rakam kartını kameraya 50–60 cm uzaktan düz tutun; ikizde belirmeli.",
              "Altlığı kameranın karşısına dik dayayın, kartlarla 47 + 38 dizin."], y + 8, no=True)
    s.alt_bilgi("Kısa deneme için 1–6. sayfaları basmak yeter")
    s.bitir()
    s.kaydet()


SAYFALAR = [("01_rakam_kartlari", rakam_kartlari), ("02_sekil_kartlari", sekil_kartlari), ("03_kesir_seti", kesir_seti),
            ("04_islem_altligi", islem_altligi), ("05_kagit_isaretci", isaretci), ("06_koli_kamera_standi", koli_standi),
            ("07_olcum_sayfasi", olcum_sayfasi)]


def main():
    font_yukle()
    for ad, f in SAYFALAR:
        yol = KLASOR / "1_kesilecekler" / f"{ad}.pdf"
        f(yol)
        print(yol.relative_to(KLASOR))
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        print("Tek dosya için: pip install pypdf")
        return
    satirlar, n = [], 2
    for dosya, ad, is_ in BASKI:
        k = len(PdfReader(str(KLASOR / f"{dosya}.pdf")).pages)
        satirlar.append((f"{n}–{n + k - 1}" if k > 1 else str(n), ad, is_))
        n += k
    gecici = KLASOR / "_kapak.pdf"
    kapak(gecici, satirlar, n - 1)
    b = PdfWriter()
    for p in [gecici] + [KLASOR / f"{dosya}.pdf" for dosya, _, _ in BASKI]:
        b.append(str(p))
    b.write(str(KLASOR / "BASKI_DOSYASI.pdf"))
    gecici.unlink()
    print(f"BASKI_DOSYASI.pdf ({len(b.pages)} sayfa)")
    w = PdfWriter()
    for p in sorted((KLASOR / "1_kesilecekler").glob("*.pdf")) + sorted((KLASOR / "2_formlar").glob("*.pdf")):
        w.append(str(p))
    w.write(str(KLASOR / "HEPSI_TEK_DOSYA.pdf"))
    print(f"HEPSI_TEK_DOSYA.pdf ({len(w.pages)} sayfa)")


if __name__ == "__main__":
    main()
