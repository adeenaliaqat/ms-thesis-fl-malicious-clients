import copy

import docx

d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")

p = d.paragraphs[5]
t = p.text
new_s = ("Later offline tests on the saved updates show that adding peer-similarity features raised label-flip recall at "
         "strong skew from 0.74 to 0.81 and macro-F1 from 0.91 to 0.94, and that a command-line prototype audit tool found "
         "all 108 attacker clients in 27 held-out runs with no honest client flagged, but it degraded on a new dataset "
         "(7.8 percent of honest client-rounds accused on Fashion-MNIST at strong skew) and on weaker attacks, so the "
         "detector must be calibrated on the target setting. ")
key = "Acting on attribution is therefore"
assert key in t
full = t.replace(key, new_s + key)
for r in p.runs[1:]:
    r._r.getparent().remove(r._r)
p.runs[0].text = full

tbl = d.tables[0]
last = tbl.rows[-1]
rows = [("7. Better features (offline)", "Can new features raise label-flip detection?",
         "Offline on saved raw updates; 405 grid runs, grouped 5-fold CV by seed, Holm correction",
         "Peer similarity: label-flip recall 0.739 to 0.811, macro-F1 0.908 to 0.936 at alpha 0.1; macro-F1 p = 0.002 for all features; recall gain p = 0.08; per-layer and own-history features gave no gain",
         "Peer-similarity features added to the plan; label flipping remains the weak class"),
        ("8. Prototype audit tool", "Does the packaged detector work, and where does it fail?",
         "Command-line tool trained without seed 0; 27 held-out runs; stress audits on Fashion-MNIST, weaker attacks, other sizes",
         "Honest accused 0 to 2.2%, attackers caught 93 to 98%, 108 of 108 attackers flagged and 0 honest; without retraining Fashion-MNIST alpha 0.1 accused 7.8% (4.0% with peer features)",
         "Calibration on the target setting is a requirement, not an option")]
for vals in rows:
    new = copy.deepcopy(last._tr)
    tbl._tbl.append(new)
    row = tbl.rows[-1]
    for c, v in zip(row.cells, vals):
        ps = c.paragraphs
        for extra in ps[1:]:
            extra._p.getparent().remove(extra._p)
        for r in ps[0].runs[1:]:
            r._r.getparent().remove(r._r)
        ps[0].runs[0].text = v

m = d.paragraphs[43]
for r in m.runs[1:]:
    pass
txt = m.text
marker = "shaped the choice to treat attribution as a detection problem with an explicit false-alarm cost."
assert marker in txt
add = (" Personally, the topic grew out of moving from detecting faults and anomalies in signals and networks to data science, "
       "and from a question that stayed with the student: when no one can look at the data, how should a system decide whom to "
       "trust, and how sure must it be before it accuses an honest participant?")
for r in m.runs[1:]:
    r._r.getparent().remove(r._r)
m.runs[0].text = txt.replace(marker, marker + add)
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("ok")
