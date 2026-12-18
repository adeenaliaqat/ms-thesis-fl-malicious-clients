"""Offline transfer tests on data/logs/logs2 (leave-one-seed-out; test seeds 0-4).

(1) heterogeneity transfer: train on one set of Dirichlet alphas, test on each alpha
(2) schedule generalisation: train on static / switch / both, test on static and switch (alpha 0.1 and 0.5)
Predictions are the plain argmax (no abstention, no persistence).
python transfer_tests.py
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from fl.features import FEATURES

root = Path(__file__).resolve().parents[3]
df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / "data/logs/logs2/*.csv")))], ignore_index=True)
keys = ["alpha", "schedule", "seed", "client"]
df = df.sort_values(keys + ["round"]).reset_index(drop=True)
g = df.groupby(keys)
EMA = [f"ema_{f}" for f in FEATURES]
for f in FEATURES:
    df[f"ema_{f}"] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
COLS = FEATURES + EMA
ALPHAS = sorted(df.alpha.unique())
TEST_SEEDS = [0, 1, 2, 3, 4]


def fit(tr):
    return RandomForestClassifier(n_estimators=150, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=2).fit(
        tr[COLS].values, tr.label.values)


def metrics(rf, te):
    p = rf.predict(te[COLS].values)
    y = te.label.values
    b, m = y == 0, y > 0
    return dict(macro_f1=f1_score(y, p, labels=[0, 1, 2, 3, 4], average="macro", zero_division=0),
                benign_fpr=float((p[b] > 0).mean()), attack_recall=float((p[m] > 0).mean()),
                labelflip_recall=float((p[y == 3] > 0).mean()))


rows = []
TRAIN_SETS = {"matched (same alpha)": None, "alpha 100 only": [100.0], "alpha 1 and 0.5": [1.0, 0.5], "alpha 0.1 and 0.05": [0.1, 0.05]}
for s in TEST_SEEDS:
    for name, aset in TRAIN_SETS.items():
        for at in ALPHAS:
            te = df[(df.alpha == at) & (df.seed == s)]
            if te.empty:
                continue
            tr = df[(df.alpha == at) & (df.seed != s)] if aset is None else df[df.alpha.isin(aset) & (df.seed != s)]
            if tr.empty:
                continue
            rows.append(dict(train=name, test_alpha=at, seed=s, **metrics(fit(tr), te)))
H = pd.DataFrame(rows)
H.to_csv(root / "results/offline/transfer_heterogeneity_folds.csv", index=False)


def ms(x):
    return f"{np.mean(x):.3f} ± {np.std(x):.3f}"


md = ["# Transfer tests (offline, logs2, leave-one-seed-out, test seeds 0-4)", ""]
for metric in ("macro_f1", "benign_fpr", "labelflip_recall"):
    t = H.pivot_table(index="train", columns="test_alpha", values=metric, aggfunc=ms)
    md += [f"## Heterogeneity transfer: {metric}", t.to_markdown(), ""]

rows = []
for s in TEST_SEEDS:
    for at in (0.1, 0.5):
        for train_sched in ("static", "switch", "both"):
            tr = df[(df.alpha == at) & (df.seed != s)]
            if train_sched != "both":
                tr = tr[tr.schedule == train_sched]
            rf = fit(tr)
            for test_sched in ("static", "switch"):
                te = df[(df.alpha == at) & (df.seed == s) & (df.schedule == test_sched)]
                rows.append(dict(alpha=at, train_schedule=train_sched, test_schedule=test_sched, seed=s, **metrics(rf, te)))
S = pd.DataFrame(rows)
S.to_csv(root / "results/offline/transfer_schedule_folds.csv", index=False)
for at in (0.1, 0.5):
    for metric in ("macro_f1", "benign_fpr", "labelflip_recall"):
        t = S[S.alpha == at].pivot_table(index="train_schedule", columns="test_schedule", values=metric, aggfunc=ms)
        md += [f"## Schedule generalisation, alpha {at:g}: {metric}", t.to_markdown(), ""]
(root / "results/offline/transfer_results.md").write_text("\n".join(md))
print("\n".join(md))
