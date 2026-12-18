import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")


def rep_all(startswith_or_contains, old, new, n_expected=1):
    k = 0
    for p in d.paragraphs:
        for r in p.runs:
            if old in r.text and startswith_or_contains in p.text:
                r.text = r.text.replace(old, new)
                k += 1
    assert k == n_expected, (old[:40], k)


rep_all("Finding 20", "No significance test was run on this transfer, so it is descriptive.",
        "Paired over the 10 seeds (Wilcoxon, Holm-corrected over nine tests), the drop in honest accusations at alpha 0.1 was significant "
        "(9 of 10 seeds improved, adjusted p = 0.035), whereas the gains in macro-F1 (adjusted p = 0.22) and label-flip recall (adjusted p = 1.0) "
        "were not, and nothing changed at alpha 0.5 or 100.")
rep_all("Paired Wilcoxon tests are uncorrected", "Paired Wilcoxon tests are uncorrected and many comparisons were made.",
        "Paired Wilcoxon tests were run per comparison, and many comparisons were made. A Holm correction over the 11 key claims of the study "
        "(Section 3.6, Findings 12 to 18) leaves nine significant at 0.05; class-aware versus hard binary at alpha 100 (adjusted p = 0.057) and "
        "the label-flip recall gain of the peer features (adjusted p = 0.16) are not, and soft versus hard binary was never different (p = 0.93). "
        "Secondary comparisons are descriptive.")
rep_all("uncorrected significance tests", "uncorrected significance tests,",
        "significance tests corrected only over the key claims,")
rep_all("Abstract", "Later offline tests on the saved updates show that adding peer-similarity features raised label-flip recall at strong skew from 0.74 to 0.81 and macro-F1 from 0.91 to 0.94,",
        "Later offline tests on the saved updates show that adding peer-similarity features raised macro-F1 at strong skew from 0.91 to 0.94 (significant after Holm correction) and label-flip recall from 0.74 to 0.81 (not significant after correction),", 0) if False else None
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("ok")
for i, p in enumerate(d.paragraphs[:8]):
    if "peer-similarity features raised" in p.text:
        print("abstract idx", i)
