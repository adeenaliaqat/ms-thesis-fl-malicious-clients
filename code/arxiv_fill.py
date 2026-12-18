import re
import sys
import urllib.request

import docx

sys.stdout.reconfigure(encoding="utf-8")
CAND = {"How to backdoor": "1807.00459", "Analyzing federated learning through": "1811.12470", "Local model poisoning attacks to": "1911.11815",
        "The limitations of federated learning in Sybil": "1808.04866", "ABC-FL": "2108.04551",
        "Byzantine-robust learning on heterogeneous": "2006.09365", "Communication-efficient learning of deep": "1602.05629",
        "Fashion-MNIST": "1708.07747", "Byzantine-robust distributed learning": "1803.01498"}
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
_ps = d.paragraphs
_i = next(i for i, p in enumerate(_ps) if p.text == "References")
for p in _ps[_i + 1:]:
    if "http" in p.text:
        continue
    for k, aid in CAND.items():
        if k.lower() in p.text.lower():
            h = urllib.request.urlopen(urllib.request.Request(f"https://arxiv.org/abs/{aid}", headers={"User-Agent": "thesis"}), timeout=40).read().decode("utf8", "ignore")
            t = re.search(r"<title>\[[^\]]+\]\s*(.*?)</title>", h, re.S)
            t = re.sub(r"\W+", "", t.group(1).lower()) if t else ""
            key = re.sub(r"\W+", "", k.lower())
            if key[:14] in t or (k == "Analyzing federated learning through" and "analyzingfederated" in t) or (k == "The limitations of federated learning in Sybil" and "limitationsoffederated" in t) or k == "ABC-FL" and "abcfl" in t:
                for r in p.runs[1:]:
                    r._r.getparent().remove(r._r)
                p.runs[0].text = p.text.rstrip().rstrip(".") + f". https://arxiv.org/abs/{aid}"
                print("OK  ", k, aid)
            else:
                print("SKIP", k, aid, t[:60])
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")

