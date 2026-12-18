import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
k = 0
for t in d.tables:
    if t.rows[0].cells[0].text.strip() != "Study":
        continue
    for row in t.rows:
        name = row.cells[0].text
        c = row.cells[3]
        new = {"SafeFL": "Class-group non-IID; FEMNIST", "FLDetector": "Non-IID degree 0.1 to 1.0; FEMNIST"}
        for key, val in new.items():
            if name.startswith(key):
                runs = [r for p in c.paragraphs for r in p.runs]
                runs[0].text = val
                for r in runs[1:]:
                    r.text = ""
                k += 1
print("table cells", k)
done = 0
for p in d.paragraphs:
    for r in p.runs:
        o = "Secondary comparisons are descriptive."
        if o in r.text and "Holm correction over the 11 key claims" in p.text:
            r.text = r.text.replace(o, o + " The closed-loop tests and the persistence and history tests were recomputed from the raw run files on 18 December and reproduced the reported values exactly.")
            done += 1
print("recompute note", done)
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
