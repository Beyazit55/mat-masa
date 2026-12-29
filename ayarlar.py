"""Mat-Masa ortak ayarları.

Tüm modüller sabitleri buradan okur. Kamera, projektör veya kart düzeni
değişirse yalnızca bu dosya düzenlenir.
"""
import cv2

# --- ArUco ---------------------------------------------------------------
# 4x4 bitlik işaretler küçük basıldığında bile kolay okunur.
# 100'lük sözlük: 0-39 rakam kartları, 40-95 ileride eklenecek parçalar
# (onluk çubuğu, kesir parçası, geometrik blok), 96-99 kalibrasyon.
SOZLUK_TURU = cv2.aruco.DICT_4X4_100

# Her rakamdan 4 kopya basılır; masada aynı rakam birden çok kez
# bulunabilsin diye her fiziksel kartın kimliği farklıdır.
#   kimlik = kopya * 10 + rakam   (kopya 0..3)
RAKAM_KOPYA_SAYISI = 4

# Kalibrasyon işaretleri projektörden yansıtılır, basılmaz.
# Sıra: sol-üst, sağ-üst, sağ-alt, sol-alt.
KALIBRASYON_IDLERI = (96, 97, 98, 99)

# --- Görüntü boyutları --------------------------------------------------
KAMERA_GENISLIK, KAMERA_YUKSEKLIK = 1280, 720
PROJEKTOR_GENISLIK, PROJEKTOR_YUKSEKLIK = 1280, 720

# --- Takip ----------------------------------------------------------------
# Bir kart bu kadar kare görünmezse masadan kaldırılmış sayılır.
# Elin kartı kısa süre örtmesi titremeye yol açmasın diye > 1.
KAYIP_KARE_SINIRI = 6
# Köşe konumlarının yumuşatılması (0 = yumuşatma yok, 0.9 = çok yavaş).
YUMUSATMA = 0.5
# Kart bu kadar pikselden fazla sıçrarsa yumuşatma yapılmaz, yeni konuma atlanır.
SICRAMA_ESIGI = 40.0

KALIBRASYON_DOSYASI = "kalibrasyon.npz"


def sozluk():
    return cv2.aruco.getPredefinedDictionary(SOZLUK_TURU)


# --- Şekil kartları (Görev 2: çevre ve alan) --------------------------------
# Her şekil kartının ortasında ŞEKİL_ISARET_CM kenarlı bir ArUco işareti vardır.
# Köşeler, işaretin merkezine göre santimetre cinsinden; x sağa, y aşağı
# (işaretin kendi kenarlarına göre). Kartlar kartlar_olustur.py ile gerçek
# boyutta basılır.
SEKIL_ISARET_CM = 4.0
SEKILLER = {
    60: ("kare", [(-5, -5), (5, -5), (5, 5), (-5, 5)]),
    61: ("dikdörtgen", [(-6, -3), (6, -3), (6, 3), (-6, 3)]),
    # 12-16-20 cm dik üçgen; işaret iç teğet çemberin merkezinde (r = 4 cm)
    62: ("dik üçgen", [(-4, 4), (12, 4), (-4, -8)]),
}


# --- Kâğıt sürümü (projektörsüz) ----------------------------------------------
# Ölçüler milimetre. Basılı parçalar ciktilar/ klasöründedir ve bu sabitlerden
# üretilir; birini değiştirirseniz ciktilar/uret.py'yi yeniden çalıştırın.
KUCUK_ISARET_MM = 30.0
# Kâğıt tasarrufu: rakam kartları 39 x 45 mm, her rakamdan 3 kopya, tek sayfa.
BASKI_KOPYA_SAYISI = 3
BASKI_KART_MM = (39.0, 45.0)

# Görev 3: bütün dairenin basılı olduğu altlık ve üstüne konan parçalar.
KESIR_R_MM = 65.0
KESIR_KARTLARI = {70: "1/2", 71: "1/4", 72: "1/4", 73: "1/3"}
# Altlıktaki iki işaretin merkezi, dairenin merkezine göre (x sağa, y aşağı)
KESIR_ALTLIK = {74: (85.0, -48.0), 75: (85.0, 48.0)}
# Her parçada işaretin merkezi, dilimin ucundan bu kadar uzaktadır (dilim ekseninde)
KESIR_ISARET_UZAKLIK_MM = 38.2

# Kâğıt işaretçi: IR kalemin yerine geçer. Ucu, işaretin merkezinden bu kadar ileride.
ISARETCI_ID = 80
ISARETCI_UC_MM = 90.0

# Ölçüm sayfası: konumları kesin bilinen 12 işaret (3 sütun x 4 satır).
OLCUM_IDLERI = tuple(range(40, 52))
OLCUM_ARALIK_MM = (60.0, 62.0)


def kart_tanimi(kimlik):
    """Kimliğe karşılık gelen (tür, değer) çiftini döndürür; tanımsızsa None."""
    if 0 <= kimlik < RAKAM_KOPYA_SAYISI * 10:
        return ("rakam", kimlik % 10)
    if kimlik in SEKILLER:
        return ("sekil", kimlik)
    if kimlik in KESIR_KARTLARI:
        return ("kesir", kimlik)
    if kimlik in KESIR_ALTLIK:
        return ("kesir_altlik", kimlik)
    if kimlik == ISARETCI_ID:
        return ("isaretci", kimlik)
    return None
