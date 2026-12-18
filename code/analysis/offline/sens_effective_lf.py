"""Sensitivity: drop label-flip client-rounds that changed zero labels (ineffective attacks), retrain and re-evaluate."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # code/ on the import path
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from fl.features import FEATURES

root = Path(__file__).resolve().parents[2]
df = pd.read_csv(root / "runs/results/pilot_results/pilot_predictions.csv")
df = df[~((df.label == 3) & (df.lf_flipped == 0))].reset_index(drop=True)
VIEWS = ["B1 single-round", "short window (3)", "B2 cumulative", "P decayed (0.7)"]
cols = {v: [f"{v}|{f}" for f in FEATURES] for v in VIEWS}
for v in VIEWS:
    df[f"p2|{v}"] = -1
for s in sorted(df.seed.unique()):
    tr, te = (df.seed != s).values, (df.seed == s).values
    for v in VIEWS:
        rf = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=4)
        rf.fit(df.loc[tr, cols[v]].values, df.loc[tr, "label"].values)
        df.loc[te, f"p2|{v}"] = rf.predict(df.loc[te, cols[v]].values)


def mf1(x, v):
    return f1_score(x.label.values, x[f"p2|{v}"].values, labels=sorted(set(x.label)), average="macro", zero_division=0)


def fpr(x, v):
    b = x[x.label == 0]
    return float((b[f"p2|{v}"] != 0).mean())


rows = []
for alpha in sorted(df.alpha.unique()):
    da = df[df.alpha == alpha]
    segs = {"static": da[da.schedule == "static"], "switch before": da[(da.schedule == "switch") & (da["round"] <= 10)],
            "switch r11-15": da[(da.schedule == "switch") & da["round"].between(11, 15)],
            "switch r16-20": da[(da.schedule == "switch") & (da["round"] > 15)]}
    for seg, d in segs.items():
        for v in VIEWS:
            f = [mf1(x, v) for _, x in d.groupby("seed")]
            p = [fpr(x, v) for _, x in d.groupby("seed")]
            rows.append(dict(alpha=alpha, segment=seg, design=v, macro_f1=f"{np.mean(f):.3f} ± {np.std(f):.3f}",
                             benign_fpr=f"{np.mean(p):.3f} ± {np.std(p):.3f}"))
R = pd.DataFrame(rows)
R.to_csv(root / "runs/results/pilot_results/pilot_table_effective_labelflip_only.csv", index=False)
print(R[R.alpha == 0.1].to_markdown(index=False))
print("rows kept:", len(df))
