import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
for p in d.paragraphs:
    if p.text.startswith("Wider related work."):
        r = p.runs[0]
        old = "These works are read at abstract level"
        assert old in r.text
        r.text = r.text.replace(old, "Adaptive model averaging for Byzantine-robust learning was proposed by Muñoz-González et al. (2019), and clustered federated anomaly detection for heterogeneous IoT networks by Sáez-de-Cámara et al. (2023). " + old)
        print("ok")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
