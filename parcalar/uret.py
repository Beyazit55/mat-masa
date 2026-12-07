"""Mat-Masa 3D baskı parçalarını üretir (STL).

Tüm ölçüler milimetredir ve aşağıdaki sabitlerden değiştirilebilir.
Bir ölçüyü değiştirdikten sonra yeniden çalıştırın:
    pip install manifold3d numpy
    python parcalar/uret.py

Çıktı: parcalar/stl/*.stl
"""
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold

# --- Genel ------------------------------------------------------------
TOL = 0.3            # geçme parçalarda boşluk; yazıcınız sıkı basıyorsa artırın
M5 = 5.5             # M5 vida deliği
CEYREK_INC = 6.8     # 1/4"-20 tripod vidası deliği (kamera ve projektör)
PROFIL = 20.0        # 20x20 sigma profil
SEG = 64             # silindir pürüzsüzlüğü

# --- IR kalem -----------------------------------------------------------
GOVDE_DIS = 28.0     # kalın gövde: kalem tutmakta zorlanan öğrenci için
GOVDE_IC = 20.4
GOVDE_BOY = 110.0
KABLO = 5.0          # USB kablo çıkış deliği
LED_GOVDE = 5.0      # 5 mm LED
DUGME = 12.3         # 12x12 mm tact buton yuvası
BUTON_CIKINTI = 1.5  # butonun gövdesinden uca doğru çıkıntısı; kendi butonunuzu ölçün
UC_BOY = 30.0
UC_YAKA = 12.0       # gövdeye geçen kısım


def silindir(boy, r, r2=None, merkez=False):
    return Manifold.cylinder(boy, r, r if r2 is None else r2, SEG, merkez)


def kutu(x, y, z):
    return Manifold.cube([x, y, z])


def oluk(x1, x2, y, z0, boy, genislik):
    """İki ucu yuvarlak yarık (ayar kanalı)."""
    a = silindir(boy, genislik / 2).translate([x1, y, z0])
    b = silindir(boy, genislik / 2).translate([x2, y, z0])
    return Manifold.batch_hull([a, b])


def ucgen_prizma(bacak, kalinlik):
    """XZ düzleminde dik üçgen, Y yönünde `kalinlik` kalınlığında."""
    kesit = CrossSection([[[0, 0], [bacak, 0], [0, bacak]]])
    return kesit.extrude(kalinlik).rotate([90, 0, 0]).translate([0, kalinlik, 0])


# --- Parçalar -----------------------------------------------------------
def kosebent():
    """20x20 profil için L köşebent: dikey direk ile yatay kolu birleştirir."""
    kol, et = 45.0, 5.0
    yatay = kutu(kol, PROFIL, et)
    dikey = kutu(et, PROFIL, kol)
    takviye = (ucgen_prizma(30, 3).translate([et, 0, et])
               + ucgen_prizma(30, 3).translate([et, PROFIL - 3, et]))
    parca = yatay + dikey + takviye
    for d in (17.0, 35.0):
        parca -= silindir(et + 2, M5 / 2).translate([d, PROFIL / 2, -1])
        parca -= silindir(et + 2, M5 / 2).rotate([0, 90, 0]).translate([-1, PROFIL / 2, d])
    return parca


def masa_tabani():
    """Masaya işkenceyle sıkıştırılan taban; dikey profil yuvaya oturur."""
    g, d, et = 120.0, 90.0, 8.0
    yuva_dis, yuva_boy = 34.0, 40.0
    taban = kutu(g, d, et)
    yuva = kutu(yuva_dis, yuva_dis, yuva_boy).translate([8, (d - yuva_dis) / 2, 0])
    parca = taban + yuva
    delik = PROFIL + TOL
    cx, cy = 8 + yuva_dis / 2, d / 2
    parca -= kutu(delik, delik, yuva_boy).translate([cx - delik / 2, cy - delik / 2, et])
    # Yan vidalar: profilin kanalındaki T somuna sıkılır
    for z in (et + 12, et + 26):
        parca -= silindir(yuva_dis + 2, M5 / 2).rotate([0, 90, 0]).translate([8 - 1, cy, z])
        parca -= silindir(yuva_dis + 2, M5 / 2).rotate([-90, 0, 0]).translate([cx, cy - yuva_dis / 2 - 1, z])
    return parca


def cihaz_tablasi():
    """Yatay kolun ucuna takılır; kamera ve projektör altına, aşağı bakacak
    şekilde 1/4" vidayla bağlanır. Yarıklar konum ayarı içindir."""
    g, d, et = 170.0, 60.0, 6.0
    parca = kutu(g, d, et)
    parca += kutu(g, 4, 6).translate([0, 2, et]) + kutu(g, 4, 6).translate([0, d - 6, et])
    for x in (70.0, 100.0):  # profile T somunla bağlantı
        parca -= silindir(et + 2, M5 / 2).translate([x, d / 2, -1])
    parca -= oluk(12, 45, d / 2, -1, et + 2, CEYREK_INC)    # kamera
    parca -= oluk(125, 158, d / 2, -1, et + 2, CEYREK_INC)  # projektör
    return parca


def kalem_ucu():
    """Kalemin ucu: LED önde, arkasında kayan itici ve 12x12 tact buton."""
    r_dis = GOVDE_DIS / 2
    koni = silindir(UC_BOY, 5.5, r_dis)
    yaka = silindir(UC_YAKA, GOVDE_IC / 2 - TOL / 2).translate([0, 0, UC_BOY])
    parca = koni + yaka
    dudak = 2.5
    parca -= silindir(dudak + 0.2, LED_GOVDE / 2 + 0.25).translate([0, 0, -0.1])
    yuva_z = 24.0
    parca -= silindir(yuva_z - dudak, 4.25).translate([0, 0, dudak])
    parca -= kutu(DUGME, DUGME, UC_BOY + UC_YAKA).translate([-DUGME / 2, -DUGME / 2, yuva_z])
    return parca


def kalem_itici():
    """LED'i dudağa bastırır, arkasıyla butona basar. Ön yüzdeki kanal ve
    yandaki oluklar LED bacaklarının arkaya geçmesi içindir."""
    dudak, yuva_z = 2.5, 24.0
    boy = (yuva_z - BUTON_CIKINTI) - (dudak + 1.0)  # LED flanşı 1 mm
    parca = silindir(boy, 4.0)
    parca -= kutu(9, 1.4, 1.5).translate([-4.5, -0.7, -0.01])  # ön yüz (z=0) kanalı
    for x in (-4.0, 4.0):
        parca -= kutu(1.6, 1.4, boy + 2).translate([x - 0.8, -0.7, -1])
    return parca


def kalem_govdesi():
    """Arkası kapalı tüp; USB kablosu arkadan çıkar."""
    parca = silindir(GOVDE_BOY, GOVDE_DIS / 2)
    parca -= silindir(GOVDE_BOY - 3, GOVDE_IC / 2).translate([0, 0, 3])
    parca -= silindir(5, KABLO / 2).translate([0, 0, -1])
    # Kaymayı önleyen sığ tutuş halkaları
    for z in (60, 70, 80):
        halka = silindir(2, GOVDE_DIS / 2 + 1) - silindir(2, GOVDE_DIS / 2 - 0.6)
        parca -= halka.translate([0, 0, z])
    return parca


PARCALAR = {
    "kosebent": (kosebent, 2),
    "masa_tabani": (masa_tabani, 1),
    "cihaz_tablasi": (cihaz_tablasi, 1),
    "kalem_ucu": (kalem_ucu, 1),
    "kalem_itici": (kalem_itici, 1),
    "kalem_govdesi": (kalem_govdesi, 1),
}


def stl_yaz(parca, yol):
    mesh = parca.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    t = np.asarray(mesh.tri_verts)
    ucgen = v[t]
    normal = np.cross(ucgen[:, 1] - ucgen[:, 0], ucgen[:, 2] - ucgen[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    kayit = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    kayit["n"], kayit["v"] = normal, ucgen
    with open(yol, "wb") as f:
        f.write(b"Mat-Masa".ljust(80, b" "))
        f.write(np.uint32(len(t)).tobytes())
        f.write(kayit.tobytes())


def main():
    klasor = Path(__file__).resolve().parent / "stl"
    klasor.mkdir(exist_ok=True)
    for ad, (fonk, adet) in PARCALAR.items():
        parca = fonk()
        assert parca.status().name == "NoError" and not parca.is_empty(), ad
        stl_yaz(parca, klasor / f"{ad}.stl")
        (x0, y0, z0), (x1, y1, z1) = parca.bounding_box()[:3], parca.bounding_box()[3:]
        print(f"{ad:15s} {adet} adet  {x1 - x0:5.1f} x {y1 - y0:5.1f} x {z1 - z0:5.1f} mm"
              f"  {parca.volume() / 1000:5.1f} cm3")


if __name__ == "__main__":
    main()
