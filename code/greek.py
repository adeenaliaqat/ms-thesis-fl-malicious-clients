import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
for p in d.paragraphs:
    for r in p.runs:
        if "Καρόπουλος, Γ." in r.text:
            r.text = r.text.replace("Καρόπουλος, Γ.", "Karopoulos, G.")
            print("greek fixed")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
