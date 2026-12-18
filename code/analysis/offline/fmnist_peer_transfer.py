"""Transfer MNIST -> Fashion-MNIST: base features vs base+peer features (no retraining on Fashion-MNIST)."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # code/ on the import path
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from feature_exp import NEW, new_feats
from fl.features import FEATURES

ROOT = Path(__file__).resolve().parents[2]
tr = pd.read_pickle(ROOT / "runs/cache/feature_exp_cache.pkl")
rows = []
for f in sorted(glob.glob(str(ROOT / "runs/logs/logs_fmnist/*.npz"))):
    c = pd.read_csv(f[:-4] + ".csv").sort_values(["round", "client"]).reset_index(drop=True)
    nf = new_feats(np.load(f)["updates"].astype(np.float32))
    for j, n in enumerate(NEW):
        c[n] = nf[c["round"].values - 1, c["client"].values, j]
    c["file"] = Path(f).stem
    rows.append(c)
te = pd.concat(rows).sort_values(["file", "client", "round"]).reset_index(drop=True)
g = te.groupby(["file", "client"])
for f in FEATURES + NEW:
    te["ema_" + f] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
base = FEATURES + ["ema_" + f for f in FEATURES]
sets = {"base": base, "base+peers": base + ["knn3", "cos_mean", "ema_knn3", "ema_cos_mean"],
        "base+all": base + NEW + ["ema_" + f for f in NEW]}
out = ["# MNIST-trained detector applied to Fashion-MNIST, feature sets compared", "",
       "| features | alpha | macro-F1 | honest accused | attacker recall | label-flip recall |", "|---|---|---|---|---|---|"]
for name, cols in sets.items():
    rf = RandomForestClassifier(n_estimators=150, min_samples_leaf=3, class_weight="balanced", random_state=0,
                                n_jobs=6).fit(tr[cols].values, tr.label.values)
    te["pred"] = rf.predict(te[cols].values)
    for a, d in te.groupby("alpha"):
        y, p = d.label.values, d.pred.values
        out.append(f"| {name} | {a} | {f1_score(y, p, labels=sorted(set(y.tolist())), average='macro', zero_division=0):.3f} | "
                   f"{(p[y == 0] > 0).mean():.3f} | {(p[y > 0] > 0).mean():.3f} | {(p[y == 3] > 0).mean():.3f} |")
(ROOT / "runs/results/analysis_final_v2/fmnist_peer_transfer.md").write_text("\n".join(out))
print("\n".join(out))
