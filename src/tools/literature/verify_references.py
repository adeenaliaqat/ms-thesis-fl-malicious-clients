import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

import docx

sys.stdout.reconfigure(encoding="utf-8")
n = lambda s: re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
ps = d.paragraphs
i = next(i for i, p in enumerate(ps) if p.text == "References")
for p in ps[i + 1:]:
    t = re.sub(r"^\[\d+\]\s*", "", p.text)
    m = re.match(r"(.+?)\((\d{4})\)\.\s*(.+?)\.\s", t)
    if not m:
        print("PARSE?", t[:80])
        continue
    auth, yr, title = m.group(1), m.group(2), m.group(3)
    first = n(auth.split(",")[0])
    u = "https://api.openalex.org/works?" + urllib.parse.urlencode({"search": title, "per-page": 5, "select": "title,authorships,publication_year", "mailto": "70189155@student.uol.edu.pk"})
    try:
        res = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "thesis"}), timeout=40).read())["results"]
    except Exception:
        res = []
    best = None
    for w in res:
        r = difflib.SequenceMatcher(None, n(w["title"] or ""), n(title)).ratio()
        if r > 0.85 and (not best or r > best[0]):
            best = (r, w)
    if not best:
        print("NOMATCH", title[:70])
    else:
        w = best[1]
        fa = [n(a["author"]["display_name"].split()[-1]) for a in w["authorships"][:3]]
        ok = first in fa or any(first in x or x in first for x in fa)
        yok = abs(int(w["publication_year"]) - int(yr)) <= 1
        if not (ok and yok):
            print("MISMATCH", title[:60], "| ours:", auth.split(",")[0], yr, "| found:", [a["author"]["display_name"] for a in w["authorships"][:3]], w["publication_year"])
    time.sleep(0.4)
print("done")
