import copy

import docx
from docx.text.paragraph import Paragraph

d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v8.docx")
src = d.paragraphs[176]
new = copy.deepcopy(src._p)
src._p.addnext(new)
p = Paragraph(new, src._parent)
for r in p.runs[1:]:
    r._r.getparent().remove(r._r)
p.runs[0].text = (
    "Finding 18, peer-relative features improve label-flip detection. Using the saved raw updates, new features were "
    "added offline without rerunning the simulator (grouped five-fold cross-validation by seed, 15 seeds, MNIST grid). "
    "Adding similarity to the three nearest peers and to the mean update raised label-flip recall at alpha 0.1 from "
    "0.739 to 0.811 and macro-F1 from 0.908 to 0.936, and cut benign false accusations from 3.8 to 2.5 percent. Adding "
    "all new features (per-layer similarity, peer similarity, own history, output-layer row statistics) gave macro-F1 "
    "0.944 and label-flip recall 0.803 at alpha 0.1; the macro-F1 gains were significant after Holm correction "
    "(p = 0.002 at alpha 0.1, 0.009 at 0.5, 0.037 at 100). Per-layer similarity and own-history features alone gave no "
    "reliable gain. The label-flip recall gain at alpha 0.1 was not significant after correction (p = 0.08), so this is "
    "a promising direction rather than a settled result, to be tested on harder data in the thesis.")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("saved")
