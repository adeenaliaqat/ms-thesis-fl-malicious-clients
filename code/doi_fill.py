import difflib
import json
import re
import sys
import time
import urllib.parse
import urllib.request

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
_ps = d.paragraphs
_i = next(i for i, p in enumerate(_ps) if p.text == "References")
for p in _ps[_i + 1:]:
    if "http" in p.text:
        continue
    body = re.sub(r"^\[\d+\] ", "", p.text)
    m = re.search(r"\(\d{4}\)\.\s*(.+?)\.\s", body)
    title = m.group(1) if m else body[:100]
    u = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": body[:200], "rows": 3, "select": "title,DOI"})
    try:
        items = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "thesis"}), timeout=40).read())["message"]["items"]
    except Exception:
        items = []
    best = None
    for it in items:
        t = (it.get("title") or [""])[0]
        r = difflib.SequenceMatcher(None, re.sub(r"\W+", "", t.lower()), re.sub(r"\W+", "", title.lower())).ratio()
        if r > 0.9 and (not best or r > best[0]):
            best = (r, it["DOI"])
    if best:
        txt = p.text.rstrip().rstrip(".") + f". https://doi.org/{best[1]}"
        for r_ in p.runs[1:]:
            r_._r.getparent().remove(r_._r)
        p.runs[0].text = txt
        print("OK  ", title[:60], best[1])
    else:
        print("MISS", title[:70])
    time.sleep(0.5)
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")

