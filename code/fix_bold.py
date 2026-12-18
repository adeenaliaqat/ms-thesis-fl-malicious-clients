import copy
import re
import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
fixed = 0


def lead_of(t):
    if t.startswith("Keywords:"):
        return "Keywords:"
    m = re.match(r"^[A-Za-z][A-Za-z ]{0,28}:", t)
    if m and not t.startswith("Server: honest, sees only the model updates") or (m and t.startswith("Server:")):
        return m.group(0)
    m = re.match(r"^(.{3,150}?[.?])\s(?=[A-Z0-9])", t)
    if m:
        return m.group(1)
    return ""


for p in d.paragraphs:
    t = p.text
    runs = [r for r in p.runs if r.text.strip()]
    if not runs or len(t) <= 150 and not t.startswith("Keywords:"):
        continue
    if not all(r.bold for r in runs) or p.style.name.startswith("Heading"):
        continue
    lead = lead_of(t)
    rpr = p.runs[0]._r.find(docx.oxml.ns.qn("w:rPr"))
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    a = p.add_run(lead)
    a.bold = True
    if rpr is not None:
        a._r.remove(a._r.find(docx.oxml.ns.qn("w:rPr"))) if a._r.find(docx.oxml.ns.qn("w:rPr")) is not None else None
        a._r.insert(0, copy.deepcopy(rpr))
    a.bold = True
    if t[len(lead):]:
        b = p.add_run(t[len(lead):])
        if rpr is not None:
            b._r.insert(0, copy.deepcopy(rpr))
        b.bold = False
    fixed += 1
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("fixed", fixed)
for p in d.paragraphs:
    if p.runs and p.runs[0].bold and len(p.text) > 150:
        print("LEAD:", p.runs[0].text[:90])
