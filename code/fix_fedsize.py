import sys

import docx

sys.stdout.reconfigure(encoding="utf-8")
d = docx.Document(r"..\docs\MS_Thesis_Synopsis_v9.docx")
n = 0
for p in d.paragraphs:
    for r in p.runs:
        o = "but their types were confused (macro-F1 0.80), which has not been diagnosed."
        if o in r.text:
            r.text = r.text.replace(o, "but their types were confused (macro-F1 0.80). A diagnosis of the saved updates shows that the stealth pair was typed as sign flipping "
                                    "(192 of 240 stealth client-rounds), because at 40 clients its features move towards the sign-flip values (median cosine -0.14 against -0.22 for sign flipping) "
                                    "while the detector had been trained at 20 clients. A detector trained and tested on 40-client logs (four-fold cross-validation by seed, six runs) typed "
                                    "all stealth rounds correctly (macro-F1 0.999), so this is a mismatch between training and deployment size, not a limit of the features.")
            n += 1
        o = "an unexplained type confusion at 40 clients,"
        if o in r.text:
            r.text = r.text.replace(o, "a type confusion at 40 clients that was traced to a training-size mismatch with only six runs to confirm it,")
            n += 1
d.save(r"..\docs\MS_Thesis_Synopsis_v9.docx")
print("edits", n)
