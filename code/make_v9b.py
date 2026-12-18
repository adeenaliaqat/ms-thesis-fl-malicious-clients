import copy

import docx
from docx.text.paragraph import Paragraph

d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
idx = next(i for i, p in enumerate(d.paragraphs) if p.text.startswith("Finding 18"))
src = d.paragraphs[idx]
new = copy.deepcopy(src._p)
src._p.addnext(new)
p = Paragraph(new, src._parent)
for r in p.runs[1:]:
    r._r.getparent().remove(r._r)
p.runs[0].text = (
    "Finding 19, a working prototype audit tool, and where it fails. The detector was packaged as a command-line tool "
    "that reads logged updates and writes a per-client, per-round report with class probabilities, an uncertain flag "
    "and a flag for human review. It never blocks a client. Features computed by the tool matched the logged features "
    "(maximum difference 0.0015). Trained on the MNIST grid without seed 0 and applied to the 27 held-out seed-0 runs, "
    "it accused 1.7, 2.2 and 0.0 percent of honest client-rounds at alpha 0.1, 0.5 and 100, caught 92.6, 95.2 and "
    "98.3 percent of attacker client-rounds, and its review flag found all 108 attacker clients and wrongly flagged no "
    "honest client. This is one held-out seed in the training setting. Applied without retraining to other settings it "
    "degraded: on Fashion-MNIST at alpha 0.1, 7.8 percent of honest client-rounds were accused (23 honest clients "
    "flagged) and 82 percent of attacker rounds caught; with weaker attacks only 68 percent of attacker rounds were "
    "caught at alpha 0.1; and in a 40-client federation 8.6 percent of honest rounds were accused at alpha 100. This "
    "supports the position that the detector must be calibrated on the target setting, which the thesis addresses "
    "through calibrated abstention and a held-out calibration protocol.")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("ok")
