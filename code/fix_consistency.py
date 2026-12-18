import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
P = d.paragraphs


def rep(i, old, new):
    r = P[i].runs[0]
    assert old in r.text, (i, old[:40])
    r.text = r.text.replace(old, new)


rep(48, "A documented systematic search across IEEE Xplore, ACM Digital Library, ScienceDirect, SpringerLink and Scopus will be completed during the first weeks of the project to confirm the gap stated in Section 2.10.",
    "A first documented search of arXiv, OpenAlex and Crossref has been completed (24 query strings, logged in the search log) and is summarised at the end of this chapter; the same queries will be repeated in IEEE Xplore, ACM Digital Library, ScienceDirect, SpringerLink and Scopus during the first weeks of the project to confirm the gap stated in Section 2.10.")
rep(71, "the systematic search described in Sections 2.1 and 3.2.5 will confirm or narrow this claim.",
    "a first search of arXiv, OpenAlex and Crossref (Section 2.1) found no paper whose abstract reports this, and the repeat in the paywalled databases (Section 3.2.5) will confirm or narrow the claim.")
rep(72, "and will be narrowed if the systematic search finds work that already attributes attack types under switching.",
    "and will be narrowed if the full-text reading or the paywalled-database search finds work that already attributes attack types under switching.")
rep(97, "Literature is collected through a documented search in IEEE Xplore, ACM Digital Library, ScienceDirect, SpringerLink and Scopus for 2021-2026,",
    "Literature is collected through a documented search, run so far on arXiv, OpenAlex and Crossref and to be repeated in IEEE Xplore, ACM Digital Library, ScienceDirect, SpringerLink and Scopus, for 2017-2026,")
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("ok")
