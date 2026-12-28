"""docs/ içindeki Markdown metinlerden basılabilir A4 PDF'ler üretir.

Gerekenler: pip install markdown pypdf, ayrıca Chrome veya Chromium.
Kullanım: python ciktilar/belge_uret.py   (ardından python ciktilar/uret.py)
"""
import csv
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown

KLASOR = Path(__file__).resolve().parent
DOCS = KLASOR.parent / "docs"
STIL = """@page{size:A4;margin:16mm 15mm 17mm;@bottom-right{content:counter(page) " / " counter(pages);font:8.5pt 'DejaVu Sans',Arial;color:#555}
@bottom-left{content:"Mat-Masa";font:8.5pt 'DejaVu Sans',Arial;color:#555}}
body{font:10.5pt/1.45 'Liberation Sans',Arial,'DejaVu Sans',sans-serif;color:#111;margin:0}
h1{font-size:19pt;margin:0 0 4mm}h2{font-size:14pt;margin:7mm 0 2mm}h3{font-size:11.5pt;margin:5mm 0 1.5mm}
h1,h2,h3{break-after:avoid;line-height:1.25}p,li{orphans:2;widows:2}p{margin:0 0 2.5mm}ul,ol{margin:0 0 3mm;padding-left:6mm}
table{border-collapse:collapse;width:calc(100% - .4mm);margin:2mm 0 4mm;font-size:9.5pt}th,td{border:.3mm solid #777;padding:1.6mm 2mm;text-align:left;vertical-align:top}
th{background:#eee}tr{break-inside:avoid}td:empty{height:7mm}thead{display:table-header-group}
code{font:9pt 'DejaVu Sans Mono',monospace;overflow-wrap:anywhere}pre{background:#f3f3f3;padding:2.5mm;white-space:pre-wrap}a{color:inherit}
.kutu{list-style:none;margin-left:-6mm}.kutu:before{content:"";display:inline-block;width:3.2mm;height:3.2mm;border:.35mm solid #111;margin-right:2.5mm;vertical-align:-.4mm}
.yeni{break-after:page}.satir{border-bottom:.3mm solid #999;height:9mm}.satir+p{margin-top:8mm}"""


def bolum(metin, baslik):
    """## başlık altındaki bölümü ayrı bir belge olarak alır."""
    m = re.search(rf"^## {re.escape(baslik)}\n(.*?)(?=^## |\Z)", metin, re.S | re.M)
    if not m:
        raise SystemExit(f"Bölüm bulunamadı: {baslik}")
    return f"# {baslik}\n{m.group(1)}"


def html_yap(md):
    md = re.sub(r"^([^\n|>*#\-\d\s][^\n]*)\n(?=[-*] |\d+\. )", r"\1\n\n", md, flags=re.M)
    g = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists"])
    g = re.sub(r"<li>(\s*<p>)?\s*\[[ x]\] ?", lambda m: '<li class="kutu">' + (m.group(1) or ""), g)
    g = re.sub(r"<td>\s*</td>", "<td></td>", g)
    return f'<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><style>{STIL}</style><body>{g}</body></html>'


def csv_md(yol, baslik, giris, sutunlar):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f))
    s = [f"# {baslik}", "", giris, "", "| " + " | ".join(sutunlar) + " |", "| " + " | ".join("---" for _ in sutunlar) + " |"]
    for r in satirlar:
        s.append("| " + " | ".join(html.escape(r.get(k, "")).replace("|", "/").replace("Görev ", "Görev&nbsp;") for k in sutunlar) + " |")
    return "\n".join(s)


def pdf_yap(md, yol):
    chrome = next((c for c in map(shutil.which, ("google-chrome", "chromium", "chromium-browser", "chrome")) if c), None)
    if not chrome:
        raise SystemExit("Chrome veya Chromium bulunamadı.")
    yol.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "b.html").write_text(html_yap(md), encoding="utf-8")
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={yol}", f"file://{t}/b.html"], check=True, capture_output=True)
    print(yol.relative_to(KLASOR))


def main():
    oku = lambda ad: (DOCS / ad).read_text(encoding="utf-8")  # noqa: E731
    izin = oku("pilot_test_izin_dosyasi.md")
    F, B = KLASOR / "2_formlar", KLASOR / "3_belgeler"
    pdf_yap(oku("olcum_formu.md"), F / "01_olcum_kayit_formu.pdf")
    gozlem = bolum(izin, "Öğretmen gözlem formu")
    bas, sorular = gozlem.split("**Açık uçlu**")   # açık uçlu sorulara yazı yeri aç
    sorular = re.sub(r"^(\d\. .*)$", r"\1\n" + '\n<div class="satir"></div>' * 5 + "\n", sorular, flags=re.M)
    pdf_yap(bas + '<div class="yeni"></div>\n\n**Açık uçlu**\n' + re.sub(r"^(\d)\. ", r"**\1.** ", sorular, flags=re.M), F / "02_ogretmen_gozlem_formu.pdf")
    pdf_yap(bolum(izin, "Veli onam formu"), F / "03_veli_onam_formu.pdf")
    pdf_yap(bolum(izin, "Ayrıntılı bilgilendirme ve gönüllü katılım formu"), F / "04_gonullu_katilim_formu.pdf")
    tid = csv_md(DOCS / "tid_cekim_listesi.csv", "TİD çekim listesi",
                 "Çektiğiniz klibin satırındaki son kutuyu işaretleyin.",
                 ["No", "Bölüm", "Türkçe karşılığı", "Klip", "Süre (sn)", "Not", "Çekildi"])
    pdf_yap(tid.replace("| hayır |", "| |"), F / "05_tid_cekim_listesi.pdf")
    for ad, yol in [("durum_raporu", "01_durum_raporu"), ("kagit_surumu", "02_kagit_surumu_kurulum"),
                    ("proje_dokumani", "03_proje_dokumani"), ("rapor_taslagi_2204A", "04_rapor_taslagi_2204A"),
                    ("pilot_test_izin_dosyasi", "05_pilot_test_izin_dosyasi"), ("ir_kalem", "06_ir_kalem")]:
        pdf_yap(oku(ad + ".md"), B / f"{yol}.pdf")


if __name__ == "__main__":
    main()
