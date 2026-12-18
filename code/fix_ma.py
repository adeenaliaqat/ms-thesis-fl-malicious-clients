import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
reps = [
    ("Two recent studies list attackers that change strategy over time as future work (Gupta et al., 2022; Ma et al., 2025).",
     "One recent study names attackers that vary attack type, and clients that switch roles over time, as future work (Gupta et al., 2022), and another names multi-round history under non-IID data (Ma et al., 2025)."),
    ("yet Gupta et al. (2022) and Ma et al. (2025) both leave this as future work.",
     "yet Gupta et al. (2022) leave this as future work and Ma et al. (2025) do not test it."),
    ("Ma et al. (2025) similarly restrict themselves to fixed-mode attacks and list changing strategies over time as future work.",
     "Ma et al. (2025) similarly restrict themselves to fixed-mode attacks; their stated limitations are IID data, homogeneous models and at most 40 percent attackers, with multi-round history named as a possible way to handle non-IID data."),
]
n = 0
for p in d.paragraphs:
    for r in p.runs:
        for o, nw in reps:
            if o in r.text:
                r.text = r.text.replace(o, nw)
                n += 1
print("paragraph edits", n)
m = 0
for t in d.tables:
    if t.rows[0].cells[0].text.strip() == "Study":
        for row in t.rows:
            if row.cells[0].text.startswith("Ma et al"):
                c = row.cells[4]
                print("Ma row dynamic cell:", repr(c.text))
                for p in c.paragraphs:
                    for r in p.runs:
                        r.text = r.text.replace("Future work", "Not tested")
                        m += 1
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("table cells touched", m)
