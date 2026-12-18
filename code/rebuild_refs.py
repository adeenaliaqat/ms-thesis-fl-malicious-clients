import copy
import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
cur = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
bak = docx.Document(r"..\docs\v9_backup.docx")


def refs_of(d):
    ps = d.paragraphs
    i = next(i for i, p in enumerate(ps) if p.text == "References")
    return ps[i], ps[i + 1:]


head, old = refs_of(cur)
_, orig = refs_of(bak)
print(len(old), "current refs;", len(orig), "original refs")
for p in old:
    p._p.getparent().remove(p._p)
anchor = head._p
for p in orig:
    new = copy.deepcopy(p._p)
    anchor.addnext(new)
    anchor = new
cur.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("restored")
