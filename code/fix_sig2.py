import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
P = d.paragraphs
n = 0
for p in P:
    for r in p.runs:
        if "leaves nine significant at 0.05; class-aware versus hard binary at alpha 100 (adjusted p = 0.057) and the label-flip recall gain of the peer features (adjusted p = 0.16) are not, and soft versus hard binary was never different (p = 0.93)." in r.text:
            r.text = r.text.replace("leaves nine significant at 0.05; class-aware versus hard binary at alpha 100 (adjusted p = 0.057) and the label-flip recall gain of the peer features (adjusted p = 0.16) are not, and soft versus hard binary was never different (p = 0.93).",
                                    "leaves eight significant at 0.05; the other three are not: soft versus hard binary (p = 0.93), class-aware versus hard binary at alpha 100 (adjusted p = 0.057) and the label-flip recall gain of the peer features (adjusted p = 0.16).")
            n += 1
        old = "raised label-flip recall at strong skew from 0.74 to 0.81 and macro-F1 from 0.91 to 0.94,"
        if old in r.text:
            r.text = r.text.replace(old, "raised macro-F1 at strong skew from 0.91 to 0.94 (significant after Holm correction) and label-flip recall from 0.74 to 0.81 (not significant after correction),")
            n += 1
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("edits", n)
