import copy
import re
import sys

import docx
from docx.oxml.ns import qn

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
for p in d.paragraphs:
    t = p.text
    if len(t) > 150 and p.runs and (not p.runs[0].text.strip() or (p.runs[0].bold and len(p.runs[0].text) > 100)):
        m = re.match(r"^(H\d\.|RQ\d \([^)]*\)\.)", t)
        lead = m.group(0) if m else ""
        if not lead:
            print("EMPTY LEAD kept:", t[:80])
            continue
        rpr = p.runs[0]._r.find(qn("w:rPr"))
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        a = p.add_run(lead)
        b = p.add_run(t[len(lead):])
        for r, bold in ((a, True), (b, False)):
            if rpr is not None:
                old = r._r.find(qn("w:rPr"))
                if old is not None:
                    r._r.remove(old)
                r._r.insert(0, copy.deepcopy(rpr))
            r.bold = bold
        print("split", lead)
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
