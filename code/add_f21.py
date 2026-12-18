import copy
import sys

import docx
from docx.text.paragraph import Paragraph

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
i = next(i for i, p in enumerate(d.paragraphs) if p.text.startswith("Finding 20"))
src = d.paragraphs[i]
new = copy.deepcopy(src._p)
src._p.addnext(new)
p = Paragraph(new, src._parent)
runs = p.runs
lead = "Finding 21, an attack type never seen in training is found if it is an outlier and missed if it mimics honest clients."
body = (" To test the closed-world concern, the detector was retrained with one attack type removed and then tested on that unseen type "
        "(grouped five-fold cross-validation by seed, MNIST grid). Unseen sign flipping, noise and stealth clients were flagged as attackers "
        "(predicted as some other attack class) in 97 to 100 percent of rounds at alpha 0.1, 93 to 98 percent at alpha 0.5 and 72 to 93 percent "
        "at alpha 100, with 3.4 percent of honest rounds flagged at alpha 0.1 (stealth at alpha 100: 90 percent). Unseen label flipping was "
        "called benign in 92, 94 and 95 percent of rounds at alpha 0.1, 0.5 and 100, and adding an unknown option (top probability below 0.6 or 0.8) raised "
        "the share flagged only to 11 to 14 percent or 16 to 21 percent. A detector therefore generalises to new attacks that behave as outliers, "
        "but not to attacks that resemble honest heterogeneous clients, which is the same bad-versus-different distinction as in the main question. "
        "The unseen types were still assigned to one of the known attack classes, so type naming itself does not generalise. Results are for one simulator and four attack types.")
for r in runs[1:]:
    r._r.getparent().remove(r._r)
runs[0].text = lead
runs[0].bold = True
r2 = copy.deepcopy(runs[0]._r)
runs[0]._r.addnext(r2)
from docx.text.run import Run
rr = Run(r2, p)
rr.text = body
rr.bold = False
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("ok")
