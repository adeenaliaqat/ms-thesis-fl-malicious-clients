import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
n = 0
for p in d.paragraphs:
    for r in p.runs:
        o = "is checked in week 1; if not, NSL-KDD is used."
        if o in r.text:
            r.text = r.text.replace(o, "is checked in week 1; if not, NSL-KDD is used. The UCI record (dataset 442, 7,062,606 instances) and its download link were confirmed reachable on 18 December; the archive size has not yet been measured.")
            n += 1
print(n)
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
