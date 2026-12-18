"""Leave-one-attack-type-out: train without one attack type, test how that unseen type is handled (any-attack flag, abstention)."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # code/ on the import path
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold

from fl.features import FEATURES

ROOT = Path(__file__).resolve().parents[2]
df = pd.read_pickle(ROOT / "runs/cache/feature_exp_cache.pkl")
cols = FEATURES + ["ema_" + f for f in FEATURES]
names = {1: "sign flip", 2: "noise", 3: "label flip", 4: "stealth"}
rows = []
gkf = GroupKFold(n_splits=5)
for held in names:
    for tr, te in gkf.split(df, groups=df.seed.values):
        trn = df.iloc[tr]
        trn = trn[trn.label != held]
        rf = RandomForestClassifier(n_estimators=120, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=6).fit(trn[cols].values, trn.label.values)
        t = df.iloc[te]
        t = t[(t.label == held) | (t.label == 0)].copy()
        P = rf.predict_proba(t[cols].values)
        cls = rf.classes_
        t["pred"] = cls[P.argmax(1)]
        t["conf"] = P.max(1)
        t["flag_attack"] = t.pred > 0
        for tau in (0.0, 0.6, 0.8):
            t[f"unk{tau}"] = (t.conf < tau)
        for a, g in t.groupby("alpha"):
            h, b = g[g.label == held], g[g.label == 0]
            rows.append(dict(held=names[held], alpha=a, seed_fold=te[0],
                             flagged_as_attack=h.flag_attack.mean(), called_benign=(h.pred == 0).mean(),
                             flagged_or_unknown_06=(h.flag_attack | h["unk0.6"]).mean(), benign_fpr_06=(b.flag_attack | b["unk0.6"]).mean(),
                             flagged_or_unknown_08=(h.flag_attack | h["unk0.8"]).mean(), benign_fpr_08=(b.flag_attack | b["unk0.8"]).mean(),
                             benign_fpr=b.flag_attack.mean()))
R = pd.DataFrame(rows)
g = R.groupby(["held", "alpha"]).mean(numeric_only=True).drop(columns="seed_fold").round(3)
L = ["# Leave-one-attack-type-out (detector never saw the held-out type in training; grouped 5-fold CV by seed, MNIST grid)", "",
     "flagged_as_attack: predicted as ANY attack class; called_benign: missed; _06/_08: also counts 'unknown' when top probability < 0.6 / 0.8 (with the benign false-flag rate under the same rule).", "",
     g.to_markdown()]
(ROOT / "runs/results/analysis_final_v2/heldout_attack_type.md").write_text("\n".join(L), encoding="utf8")
print("\n".join(L))
