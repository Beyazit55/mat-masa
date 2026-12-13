"""Katman 4: Görev motoru.

Görevler kamerayı ve projektörü bilmez. Her karede bir `Girdi` alır
(masadaki nesneler, imleç, kalem olayı, zaman) ve bir `Cikti` döndürür:
öğrenciye söylenecek yönerge ve masaya çizilecek şekillerin listesi.
Böylece görevler kamera olmadan, sahte girdilerle test edilebilir.
"""
import csv
import time
from dataclasses import dataclass, field
from pathlib import Path

DUZEY_ADLARI = {3: "tam destek", 2: "ipucu", 1: "odak", 0: "destek yok"}


# --- Girdi / çıktı --------------------------------------------------------
@dataclass
class Girdi:
    nesneler: list                # masa_durumu.Nesne listesi
    t: float                      # saniye (time.monotonic)
    imlec: object = None          # parmak ya da fare konumu (masa koordinatı) veya None
    kalem: object = None          # kalem.KalemOlayi veya None
    genislik: int = 1280          # masa (projektör) boyutu, piksel
    yukseklik: int = 720


@dataclass
class Cizim:
    """Masa koordinatında tek bir çizim komutu. Sunum katmanı bunu çizer.

    tur: "cokgen" (noktalar, dolu), "cizgi" (noktalar), "daire" (merkez, r, dolu),
         "yazi" (konum, metin, boyut), "ok" (noktalar: başlangıç, kontrol, bitiş),
         "odak" (dikdortgen: x0, y0, x1, y1 dışında kalan alan karartılır),
         "onay" (merkez)
    renk: "isik" (sarı), "vurgu" (mercan), "dogru" (yeşil), "beyaz", "soluk"
    """
    tur: str
    renk: str = "isik"
    noktalar: list = None
    merkez: tuple = None
    r: float = 0
    dolu: bool = False
    konum: tuple = None
    metin: str = ""
    boyut: int = 28
    kalinlik: int = 3
    dikdortgen: tuple = None
    alfa: float = 1.0


@dataclass
class Cikti:
    yonerge: str = ""
    cizimler: list = field(default_factory=list)
    bitti: bool = False


# --- Azalan destek --------------------------------------------------------
class Destek:
    """İpucu düzeyi 3 (tam destek) ile 0 (destek yok) arasında.

    Kural: ilk denemede doğru yapılan 3 adımda bir kademe azalır;
    aynı adımda 2 kez takılınca bir kademe artar.
    """

    def __init__(self, duzey=3, azalan=True, seri_esigi=3, hata_esigi=2):
        self.duzey = duzey
        self.azalan = azalan
        self.seri_esigi = seri_esigi
        self.hata_esigi = hata_esigi
        self.seri = 0
        self.adim_hata = 0
        self.takildi = False   # bu adımda en az bir kez takıldı mı

    def dogru(self):
        """Adım doğru tamamlandı. Düzey değiştiyse True döndürür."""
        ilk_denemede = not self.takildi
        self.adim_hata = 0
        self.takildi = False
        self.seri = self.seri + 1 if ilk_denemede else 0
        if self.azalan and self.seri >= self.seri_esigi and self.duzey > 0:
            self.duzey -= 1
            self.seri = 0
            return True
        return False

    def hata(self):
        """Öğrenci takıldı. Düzey değiştiyse True döndürür."""
        self.adim_hata += 1
        self.takildi = True
        self.seri = 0
        if self.adim_hata >= self.hata_esigi and self.duzey < 3:
            self.duzey += 1
            self.adim_hata = 0
            return True
        return False


# --- Oturum kaydı -----------------------------------------------------------
class Kayit:
    """Süreç odaklı değerlendirme için her olayı CSV'ye yazar.

    Dosya: oturumlar/YYYY-AA-GG_SSDDss.csv. klasor=None ise yalnız bellekte tutar.
    """

    ALANLAR = ["saat", "gorev", "olay", "adim", "ipucu_duzeyi", "sure_sn"]

    def __init__(self, klasor="oturumlar"):
        self.satirlar = []
        self._adim_basi = time.monotonic()
        self.yol = None
        if klasor:
            Path(klasor).mkdir(exist_ok=True)
            self.yol = Path(klasor) / time.strftime("%Y-%m-%d_%H%M%S.csv")
            with open(self.yol, "w", newline="", encoding="utf-8-sig") as f:
                csv.writer(f).writerow(self.ALANLAR)

    def adim_basladi(self, t=None):
        self._adim_basi = time.monotonic() if t is None else t

    def yaz(self, gorev, olay, adim, duzey, t=None):
        t = time.monotonic() if t is None else t
        satir = [time.strftime("%H:%M:%S"), gorev, olay, adim, duzey,
                 f"{t - self._adim_basi:.1f}"]
        self.satirlar.append(dict(zip(self.ALANLAR, satir)))
        if self.yol:
            with open(self.yol, "a", newline="", encoding="utf-8-sig") as f:
                csv.writer(f).writerow(satir)


# --- Görev tabanı ve motor -------------------------------------------------
class Gorev:
    ad = "görev"

    def baslat(self, motor, t):
        pass

    def guncelle(self, girdi, motor):
        return Cikti()


class GorevMotoru:
    def __init__(self, gorevler, destek=None, kayit=None, odak=True):
        self.gorevler = gorevler
        self.destek = destek or Destek()
        self.kayit = kayit or Kayit(klasor=None)
        self.odak = odak            # odak ışığı profili
        self.indeks = 0
        self._baslatildi = False

    @property
    def gorev(self):
        return self.gorevler[self.indeks]

    def sec(self, indeks, t=None):
        self.indeks = indeks % len(self.gorevler)
        self._baslatildi = False

    def sonraki(self, t=None):
        self.sec(self.indeks + 1, t)

    def olay(self, olay, adim, t):
        self.kayit.yaz(self.gorev.ad, olay, adim, self.destek.duzey, t)

    def dogru(self, adim, t):
        self.olay("doğru", adim, t)
        if self.destek.dogru():
            self.olay("ipucu azaldı", "-", t)
        self.kayit.adim_basladi(t)

    def hata(self, adim, aciklama, t):
        self.olay(f"yeniden dene ({aciklama})", adim, t)
        if self.destek.hata():
            self.olay("ipucu arttı", "-", t)

    def guncelle(self, girdi):
        if not self._baslatildi:
            self.gorev.baslat(self, girdi.t)
            self.kayit.adim_basladi(girdi.t)
            self._baslatildi = True
        return self.gorev.guncelle(girdi, self)
