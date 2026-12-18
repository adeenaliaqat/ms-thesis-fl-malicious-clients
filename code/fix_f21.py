import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
for p in d.paragraphs:
    for r in p.runs:
        if "93 to 98 percent at alpha 0.5" in r.text:
            r.text = r.text.replace("93 to 98 percent at alpha 0.5", "97 to 98 percent at alpha 0.5")
            print("fixed")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
s = open("make_slides.py", encoding="utf8").read()
s = s.replace("flagged as attackers in 90 to 100% of rounds at alpha 0.1 and 0.5", "flagged as attackers in 97 to 100% of rounds at alpha 0.1 and 0.5")
open("make_slides.py", "w", encoding="utf8").write(s)
