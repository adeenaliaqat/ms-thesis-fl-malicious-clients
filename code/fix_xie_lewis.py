import copy
import re
import sys

import docx
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")

# 1. in-text attribution fix
n = 0


def fix_text(par):
    global n
    for r in par.runs:
        if "Xie et al. (2023)" in r.text or "Xie et al., 2023" in r.text:
            r.text = r.text.replace("Xie et al. (2023)", "Lewis et al. (2023)").replace("Xie et al., 2023", "Lewis et al., 2023")
            n += 1


for p in d.paragraphs:
    fix_text(p)
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                fix_text(p)
print("in-text fixes:", n)

# 2. rebuild reference list robustly
ps = d.paragraphs
hi = next(i for i, p in enumerate(ps) if p.text == "References")
refs = ps[hi + 1:]


def full_text(p):
    return "".join(t.text or "" for t in p._p.iter(qn("w:t")))


entries = []
for p in refs:
    t = re.sub(r"^\[\d+\]\s*", "", full_text(p)).strip()
    if t.startswith("Xie, C., Koyejo, O., & Gupta, I. (2023)"):
        t = ("Lewis, C., Varadharajan, V., & Noman, N. (2023). Attacks against federated learning defense systems and their mitigation. "
             "Journal of Machine Learning Research, 24(30), 1\u201350. https://jmlr.org/papers/v24/22-0014.html")
        print("reference 54 replaced")
    if t.startswith("Adaptive adversaries in Byzantine-robust federated learning"):
        t = ("Szel\u0105g, J. K., Chin, J.-J., & Yip, S.-C. (2025). Adaptive adversaries in Byzantine-robust federated learning: A survey. "
             "IACR Cryptology ePrint Archive, Report 2025/510. https://eprint.iacr.org/2025/510")
        print("reference 1 completed with authors")
    entries.append(t)
entries.sort(key=lambda s: re.sub(r"\W+", "", s.lower()))
proto = refs[0]
rpr = proto._p.find(".//" + qn("w:rPr"))
ppr = proto._p.find(qn("w:pPr"))
for p in refs[len(entries):]:
    p._p.getparent().remove(p._p)
for p, text in zip(refs, entries):
    for ch in list(p._p):
        if ch.tag != qn("w:pPr"):
            p._p.remove(ch)


def mk_run(par, txt, link=False):
    r = OxmlElement("w:r")
    pr = copy.deepcopy(rpr) if rpr is not None else OxmlElement("w:rPr")
    if link:
        for tag in ("w:color", "w:u"):
            for e in pr.findall(qn(tag)):
                pr.remove(e)
        c = OxmlElement("w:color"); c.set(qn("w:val"), "0563C1")
        u = OxmlElement("w:u"); u.set(qn("w:val"), "single")
        pr.append(c); pr.append(u)
    r.append(pr)
    t = OxmlElement("w:t"); t.text = txt; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    return r


links = 0
for k, (p, text) in enumerate(zip(refs, entries), 1):
    m = re.search(r"https?://\S+", text)
    pre, url, post = text, None, ""
    if m:
        url = m.group(0).rstrip(".,;)")
        post = m.group(0)[len(url):]
        pre = text[:m.start()]
    p._p.append(mk_run(p, f"[{k}] " + pre))
    if url:
        rid = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
        h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
        h.append(mk_run(p, url, link=True))
        p._p.append(h)
        links += 1
        if post:
            p._p.append(mk_run(p, post))
    p.paragraph_format.left_indent = docx.shared.Cm(1.0)
    p.paragraph_format.first_line_indent = docx.shared.Cm(-1.0)
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print(len(entries), "refs,", links, "links")
