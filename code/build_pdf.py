"""Build the synopsis PDF: pandoc docx->html, print CSS (A4 portrait-ish Letter, 2.54 cm margins), Edge print, page numbers, contact sheets."""
import os
import re
import subprocess
import sys
from pathlib import Path

import pymupdf
import pypandoc

DOCS = Path(r"C:\Users\muhammad.subhan\Downloads\Thesis\docs")
SRC = DOCS / "MS_Thesis_Synopsis_v9.docx"
HTML = DOCS / "_syn.html"
PDF = DOCS / "MS_Thesis_Synopsis_v9.pdf"
CSS = """
@page { size: A4; margin: 2.54cm; }
html { font-size: 12pt; }
body { font-family: 'Times New Roman', Times, serif; font-size: 12pt; line-height: 1.35; margin: 0; max-width: none; text-align: justify; color: #000; }
p { margin: 0 0 7pt 0; orphans: 3; widows: 3; }
h1 { font-size: 16pt; } h2 { font-size: 14pt; margin: 16pt 0 6pt; } h3 { font-size: 12.5pt; margin: 12pt 0 4pt; } h4 { font-size: 12pt; font-style: italic; }
h1,h2,h3,h4 { font-weight: bold; page-break-after: avoid; break-after: avoid; text-align: left; }
strong, b { font-weight: bold; }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt; line-height: 1.15; text-align: left; margin: 6pt 0 10pt; break-inside: avoid; page-break-inside: avoid; }
th, td { border: 0.6pt solid #666; padding: 2pt 3pt; vertical-align: top; }
th { background: #e9edf3; font-weight: bold; }
table:has(tbody tr:nth-child(8)) { font-size: 7.8pt; line-height: 1.1; }\nthead { display: table-header-group; } tr { break-inside: avoid; }
img { max-width: 100%; height: auto; break-inside: avoid; }
figure { margin: 8pt 0; break-inside: avoid; }
a { color: #0b4f9e; text-decoration: none; word-break: break-all; }
li { margin-bottom: 3pt; }
.keep { break-inside: avoid; page-break-inside: avoid; }
"""


def main():
    css = DOCS / "_syn.css"
    css.write_text(CSS, encoding="utf8")
    pypandoc.convert_file(str(SRC), "html", outputfile=str(HTML), extra_args=["--standalone", "--embed-resources", "-M", "pagetitle=Synopsis", "--css", str(css)])
    h = HTML.read_text(encoding="utf8")
    h = re.sub(r"<style>.*?</style>", "", h, count=1, flags=re.S) if "max-width: 36em" in h else h
    h = h.replace("</head>", f"<style>{CSS}</style></head>")
    cap = r"<p>(?:<[^>]+>)*(?:Table|Figure) \d+\.\d+\.(?:(?!</p>).)*</p>"
    h = re.sub(r"(" + cap + r"\s*)(<table.*?</table>)", r'<div class="keep">\1\2</div>', h, flags=re.S)
    h = re.sub(r"(?<!<div class=\"keep\">)(<table.*?</table>)(\s*" + cap + r")", r'<div class="keep">\1\2</div>', h, flags=re.S)
    HTML.write_text(h, encoding="utf8")
    edge = next(p for p in [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"] if os.path.exists(p))
    tmp = DOCS / "_tmp.pdf"
    subprocess.run([edge, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={tmp}", HTML.as_uri()], check=True, timeout=180)
    d = pymupdf.open(tmp)
    for i, pg in enumerate(d):
        if i == 0:
            continue
        r = pg.rect
        pg.insert_text((r.width / 2 - 6, r.height - 30), str(i + 1), fontsize=9, fontname="tiro")
    d.save(PDF)
    d.close()
    tmp.unlink()
    HTML.unlink()
    css.unlink()
    d = pymupdf.open(PDF)
    out = DOCS / "_shots"
    out.mkdir(exist_ok=True)
    for f in out.glob("*.png"):
        f.unlink()
    n = d.page_count
    for k in range(0, n, 6):
        pix = [d[i].get_pixmap(dpi=45) for i in range(k, min(k + 6, n))]
        w, hh = pix[0].width, pix[0].height
        sheet = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, w * 3, hh * 2), False)
        sheet.clear_with(255)
        for j, p in enumerate(pix):
            p.set_origin((j % 3) * w, (j // 3) * hh)
            sheet.copy(p, p.irect)
        sheet.save(out / f"sheet_{k // 6 + 1}.png")
    print("pages", n, "links", sum(len(p.get_links()) for p in d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()



