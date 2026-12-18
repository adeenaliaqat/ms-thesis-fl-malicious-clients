import re
import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
NAME = "Mubashar Siddique"
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
n = 0


def fix(par):
    global n
    if "[to be confirmed]" in par.text or "[to be added]" in par.text:
        for r in par.runs:
            if "[to be" in r.text:
                r.text = re.sub(r"\[to be (confirmed|added)\]", NAME, r.text)
                n += 1


for p in d.paragraphs:
    fix(p)
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                fix(p)
for s in d.sections:
    for p in list(s.header.paragraphs) + list(s.footer.paragraphs):
        fix(p)
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("synopsis replaced:", n, "| remaining:", sum("[to be" in p.text for p in d.paragraphs))
