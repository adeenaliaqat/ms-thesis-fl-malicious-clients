import copy
import re
import sys

import docx
from docx.oxml.ns import qn

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
for p in d.paragraphs:
    t = p.text
    lead = ""
    if t.startswith("System utility (closed-loop runs):"):
        lead = "System utility (closed-loop runs):"
    elif t.startswith("Finding 7, a modest advantage"):
        lead = re.match(r"^(.*?\.)\s", t).group(1)
    elif re.match(r"^(RQ4|H4)", t) and len(t) > 100:
        lead = re.match(r"^(RQ4 \([^)]*\)\.|H4\.)", t).group(0)
    if not lead:
        continue
    if p.runs[0].bold and p.runs[0].text == lead:
        continue
    rpr = p.runs[0]._r.find(qn("w:rPr"))
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    for txt, bold in ((lead, True), (t[len(lead):], False)):
        r = p.add_run(txt)
        old = r._r.find(qn("w:rPr"))
        if old is not None:
            r._r.remove(old)
        if rpr is not None:
            r._r.insert(0, copy.deepcopy(rpr))
        r.bold = bold
    print("lead:", lead[:60])
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
n = sum(1 for p in d.paragraphs if len(p.text) > 150 and all(r.bold for r in p.runs if r.text.strip()))
print("still fully bold:", n)
