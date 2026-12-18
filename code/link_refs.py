import copy
import re
import sys

import docx
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import RGBColor

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
ps = d.paragraphs
i = next(i for i, p in enumerate(ps) if p.text == "References")
refs = ps[i + 1:]


def add_link(par, url, rpr):
    rid = par.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    pr = copy.deepcopy(rpr) if rpr is not None else OxmlElement("w:rPr")
    for tag in ("w:color", "w:u"):
        for e in pr.findall(qn(tag)):
            pr.remove(e)
    c = OxmlElement("w:color")
    c.set(qn("w:val"), "0563C1")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    pr.append(c)
    pr.append(u)
    r.append(pr)
    t = OxmlElement("w:t")
    t.text = url
    r.append(t)
    h.append(r)
    par._p.append(h)


n_links = 0
for k, p in enumerate(refs, 1):
    text = p.text
    if re.match(r"\[\d+\] ", text):
        text = text.split("] ", 1)[1]
    m = re.search(r"https?://\S+", text)
    rpr = p.runs[0]._r.find(qn("w:rPr")) if p.runs else None
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    pre, url = (text[:m.start()], m.group(0)) if m else (text, None)
    post = ""
    if url:
        stripped = url.rstrip(".,;)")
        post = url[len(stripped):]
        url = stripped
    run = p.add_run(f"[{k}] " + pre)
    if rpr is not None:
        run._r.insert(0, copy.deepcopy(rpr))
    if url:
        add_link(p, url, rpr)
        n_links += 1
        if post:
            r2 = p.add_run(post)
            if rpr is not None:
                r2._r.insert(0, copy.deepcopy(rpr))
    p.paragraph_format.left_indent = docx.shared.Cm(1.0)
    p.paragraph_format.first_line_indent = docx.shared.Cm(-1.0)
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print(len(refs), "refs;", n_links, "hyperlinks")
print([p.text[:70] for p in d.paragraphs[i + 1:i + 4]])
