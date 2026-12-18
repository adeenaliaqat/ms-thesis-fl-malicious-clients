import copy

import docx
from docx.text.paragraph import Paragraph

d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")


def after(par, text):
    new = copy.deepcopy(par._p)
    par._p.addnext(new)
    p = Paragraph(new, par._parent)
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)
    p.runs[0].text = text
    return p


i = next(i for i, p in enumerate(d.paragraphs) if p.text.startswith("Finding 19"))
after(d.paragraphs[i],
      "Finding 20, peer features reduce false accusations when the detector is moved to a new dataset. The MNIST-trained "
      "detector was applied without retraining to the Fashion-MNIST logs. At alpha 0.1, adding peer-similarity features "
      "lowered the honest accusation rate from 7.3 to 4.0 percent and raised macro-F1 from 0.853 to 0.877; with all new "
      "features the rate was 2.5 percent and macro-F1 0.873. Label-flip recall stayed low (0.39 with base features, 0.40 "
      "with peer features, 0.32 with all features at alpha 0.1), and at alpha 0.5 and 100 the differences were small. No "
      "significance test was run on this transfer, so it is descriptive.")

j = next(i for i, p in enumerate(d.paragraphs) if p.text.startswith("The closest published work is MUD-HoG"))
after(d.paragraphs[j],
      "Search method and novelty claim. A structured search was run on 18 December 2026 with ten query strings (attack-type "
      "identification, non-IID false positives, adaptive and temporal attackers, abstention and attribution, and network "
      "intrusion benchmarks) against arXiv, OpenAlex and Crossref, returning 431 unique records from 2017 onward (276 after a "
      "title filter). Paywalled databases were not searched directly, and the closest papers were read at abstract level. "
      "Detectors such as TMRGNN (2026), MUD-HoG (2022), Ma et al. (2025) and ABC-FL (2021) separate malicious from benign "
      "clients, including under non-IID data and temporal attacks, but none of their abstracts reports assigning a client to "
      "an attack type from its updates. The gap is therefore stated as, to our knowledge, open; the full text of the closest "
      "papers will be read before the thesis claims novelty. The full log is in the search log appendix.")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("ok")
