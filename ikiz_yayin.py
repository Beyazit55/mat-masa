"""Dijital ikize canlı yayın.

Gerçek masanın durumunu (kartlar, yönerge, ipucu düzeyi) yerel bir adresten
JSON olarak sunar; ikiz sayfası bu adresi saniyede birkaç kez okuyup 3B masayı
gerçeğiyle eşitler. Aynı sunucu web/ ve ikiz/ sayfalarını da açar.

Yalnız bu bilgisayardan erişilir (127.0.0.1). Kamera görüntüsü yayınlanmaz ve
kaydedilmez; yalnız kart kimlikleri ve konumları gider.
"""
import functools
import http.server
import json
import threading
import time
from pathlib import Path

KOK = Path(__file__).resolve().parent
KAPI = 8770


class _Istek(http.server.SimpleHTTPRequestHandler):
    yayin = None

    def do_GET(self):
        if self.path.split("?")[0] != "/durum":
            return super().do_GET()
        govde = self.yayin.json()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def log_message(self, *_):
        pass


class IkizYayini:
    def __init__(self, kapi=KAPI):
        self._kilit = threading.Lock()
        self._durum = {"hazir": False}
        self._son = None
        self._fps = 0.0
        istek = type("Istek", (_Istek,), {"yayin": self})
        self._sunucu = http.server.ThreadingHTTPServer(
            ("127.0.0.1", kapi), functools.partial(istek, directory=str(KOK)))
        self.kapi = self._sunucu.server_address[1]
        self.adres = f"http://localhost:{self.kapi}/ikiz/?canli=python"
        threading.Thread(target=self._sunucu.serve_forever, daemon=True).start()

    def guncelle(self, nesneler, cikti, motor, imlec, genislik, yukseklik):
        t = time.monotonic()
        if self._son is not None:
            self._fps = .9 * self._fps + .1 / max(t - self._son, 1e-3)
        self._son = t
        durum = {
            "hazir": True, "zaman": time.time(), "fps": round(self._fps, 1),
            "genislik": genislik, "yukseklik": yukseklik,
            "gorev": motor.indeks + 1, "yonerge": cikti.yonerge, "bitti": bool(cikti.bitti),
            "duzey": motor.destek.duzey,
            "imlec": None if imlec is None else [round(float(v), 1) for v in imlec],
            "nesneler": [{"kimlik": n.kimlik, "koseler": n.koseler.round(1).tolist()} for n in nesneler],
        }
        with self._kilit:
            self._durum = durum

    def json(self):
        with self._kilit:
            return json.dumps(self._durum, ensure_ascii=False).encode("utf-8")

    def kapat(self):
        self._sunucu.shutdown()
        self._sunucu.server_close()
