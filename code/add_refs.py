"""Add verified references (metadata fetched from OpenAlex by DOI) to synopsis v9, keeping the list alphabetical."""
import copy
import json
import re
import sys
import urllib.request

import docx
from docx.text.paragraph import Paragraph

sys.stdout.reconfigure(encoding="utf-8")
DOIS = """10.48550/arxiv.2007.05084 10.14722/ndss.2022.23156 10.1109/access.2023.3238823 10.1109/icdcs51616.2021.00086
10.14722/diss.2020.23003 10.1109/icdcs.2019.00080 10.48550/arxiv.1911.12560 10.1109/tdsc.2021.3135422
10.1109/icdcs.2019.00080 10.1109/iccv51070.2023.00429 10.14722/ndss.2024.23 10.1186/s42400-021-00105-6
10.1016/j.ins.2026.124501 10.1109/coins69995.2026.11715581 10.48550/arxiv.2311.05826 10.14722/ndss.2021.24498
10.48550/arxiv.1903.03936 10.1109/tnnls.2022.3216981 10.1016/j.cose.2023.103299""".split()
# DOIs for items found by title in candidates2.json
c2 = json.load(open("../literature/candidates2.json", encoding="utf8"))
for t in ["FLARE: Defending Federated Learning against Model Poisoning", "CrowdGuard", "FreqFed", "BayBFed",
          "Intrusion Detection Based on Federated Learning: A Systematic Review", "Anomaly detection and defense techniques in federated learning",
          "Personalized federated learning-based intrusion detection system: Poisoning", "Byzantine-Robust Federated Machine Learning through Adaptive Model Averaging",
          "Poisoning with Cerberus"]:
    for h in c2:
        if h["title"].startswith(t):
            DOIS.append(h["url"].replace("https://doi.org/", ""))
            break
    else:
        print("not found in candidates:", t)


def fetch(doi):
    try:
        r = urllib.request.urlopen(urllib.request.Request(f"https://api.openalex.org/works/doi:{doi}?mailto=70189155@student.uol.edu.pk",
                                                          headers={"User-Agent": "thesis"}), timeout=40)
        return json.loads(r.read())
    except Exception:
        return None


def fmt(w):
    names = []
    for a in w["authorships"]:
        n = a["author"]["display_name"].split()
        names.append(f"{n[-1]}, " + " ".join(x[0] + "." for x in n[:-1]))
    if len(names) > 6:
        names = names[:6] + ["et al."]
    au = ", ".join(names[:-1]) + (", & " if len(names) > 1 and names[-1] != "et al." else ", ") + names[-1] if len(names) > 1 else names[0]
    if names[-1] == "et al.":
        au = ", ".join(names[:-1]) + ", et al."
    src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "arXiv"
    return f"{au} ({w['publication_year']}). {w['title'].rstrip('.')}. {src}. {w['doi']}"


d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
ps = d.paragraphs
i = next(i for i, p in enumerate(ps) if p.text == "References")
refs = ps[i + 1:]
existing = " ".join(p.text.lower() for p in refs)
new, bad = [], []
for doi in dict.fromkeys(DOIS):
    w = fetch(doi)
    if not w or not w.get("title"):
        bad.append(doi)
        continue
    if re.sub(r"\W+", "", w["title"].lower())[:40] in re.sub(r"\W+", "", existing):
        print("already cited:", w["title"][:60])
        continue
    new.append(fmt(w))
for b in bad:
    print("UNRESOLVED:", b)
proto = refs[0]
for text in new:
    p_ = copy.deepcopy(proto._p)
    refs[-1]._p.addnext(p_)
    q = Paragraph(p_, proto._parent)
    for r in q.runs[1:]:
        r._r.getparent().remove(r._r)
    q.runs[0].text = text
    refs.append(q)
ps = d.paragraphs
i = next(i for i, p in enumerate(ps) if p.text == "References")
allr = ps[i + 1:]
texts = sorted(allr, key=lambda p: re.sub(r"\W+", "", p.text.lower()))
anchor = ps[i]._p
for p in texts:
    anchor.addnext(p._p)
    anchor = p._p
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print(len(new), "added;", len(allr), "total")
for t in new:
    print("-", t[:150])
