import copy
import re
import sys

import docx
from docx.text.paragraph import Paragraph

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
for p in d.paragraphs:
    if "Καρόπουλος" in p.text:
        for r in p.runs:
            r.text = r.text.replace("Καρόπουλος, Γ.", "Karopoulos, G.")
        print("fixed greek")
    if p.text.startswith("Gupta, A."):
        print(p.text[:200])

j = next(i for i, p in enumerate(d.paragraphs) if p.text.startswith("Search method and novelty claim"))
src = d.paragraphs[j]
new = copy.deepcopy(src._p)
src._p.addnext(new)
p = Paragraph(new, src._parent)
for r in p.runs[1:]:
    r._r.getparent().remove(r._r)
p.runs[0].text = (
    "Wider related work. Backdoor-oriented detectors inspect client updates or models and accept or reject them: DeepSight "
    "(Rieger et al., 2022), CrowdGuard (Rieger et al., 2024), FreqFed (Fereidooni et al., 2024), BayBFed (Kumari et al., 2023), "
    "BaFFLe (Andreina et al., 2021) and the multi-metrics method of Huang et al. (2023). Detectors aimed at model or label "
    "poisoning include LoMar (Li et al., 2021), FLARE (Wang et al., 2022), the honest-score selection of Li et al. (2023) and "
    "TRDL (Babar et al., 2026), and similarity-based work addresses Sybil and free-riding clients (Fung et al., 2020; Lin et al., "
    "2019). Stronger attacks that these defences must face are described by Wang et al. (2020), Lyu et al. (2023), Xie et al. "
    "(2020) and Shejwalkar and Houmansadr (2021), and an unsupervised offline detector that avoids prior knowledge of attack "
    "types is WaSA (Licciardi, 2026). In network settings, federated anomaly detection for IoT was introduced by Nguyen et al. "
    "(2019), poisoning of federated intrusion detection is studied by Thein et al. (2023), and reviews of the area are given by "
    "Hernandez-Ramos et al. (2025) and Zhang et al. (2024). Broad surveys of poisoning attacks and defences include Xia et al. "
    "(2023), Liu et al. (2022) and Lyu et al. (2022). These works are read at abstract level for this synopsis and are cited "
    "for context; as in the closest papers, their abstracts describe accepting, rejecting or down-weighting clients rather than "
    "naming the attack type.")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("ok")
