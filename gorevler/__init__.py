"""Mat-Masa görevleri. Her görev gorev_motoru.Gorev'den türer."""
from gorevler.cevre_alan import CevreAlan
from gorevler.eldeli_toplama import EldeliToplama
from gorevler.kesir import KesirBirlestirme


def tum_gorevler():
    return [EldeliToplama(), CevreAlan(), KesirBirlestirme()]
