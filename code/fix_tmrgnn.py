import re
import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
P = d.paragraphs
r = P[60].runs[0]
m = re.search(r"this thesis has only a[^.]*\.", r.text)
print("old:", m.group(0))
r.text = r.text.replace(m.group(0),
    "its full text was read for this synopsis. It evaluates five attack types (label flipping, backdoor, free-riding, gradient lie and drift) "
    "and reports recall and precision for each, but its output is one anomaly score per client turned into a binary decision by voting "
    "(flagged in at least two of the last four rounds), so it does not say which attack a client is running. Its attacks start early, start "
    "late or drift slowly, which differs from a client that changes from one attack type to another. It reports precision as low as 0.63 "
    "for some attacks under non-IID data and accepts occasional false positives in exchange for recall; its future work lists adaptive and "
    "colluding adversaries, uncertainty-based dynamic thresholds and personalised baselines, which this thesis addresses in part.")
r = P[61].runs[0]
r.text = r.text.replace("and the closest papers were read at abstract level.", "and the closest papers were read at abstract level, except TMRGNN, which was read in full.")
r.text = r.text.replace("none of their abstracts reports assigning", "none of their abstracts (and, for TMRGNN, none of its full text) reports assigning")
r = P[62].runs[0]
r.text = r.text.replace("These works are read at abstract level", "These works, other than TMRGNN, are read at abstract level")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("ok")
