"""Paired significance on the MNIST->Fashion-MNIST transfer (per-seed means, Wilcoxon) plus Holm over the study's key claims."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # code/ on the import path
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from feature_exp import NEW, new_feats
from fl.features import FEATURES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/results/analysis_final_v2"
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
sets = {"base": base, "peers": base + ["knn3", "cos_mean", "ema_knn3", "ema_cos_mean"]}
res = []
for name, cols in sets.items():
    rf = RandomForestClassifier(n_estimators=150, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=6).fit(tr[cols].values, tr.label.values)
    te["pred"] = rf.predict(te[cols].values)
    for (a, sd, fl), d in te.groupby(["alpha", "seed", "file"]):
        y, p = d.label.values, d.pred.values
        res.append(dict(set=name, alpha=a, seed=sd, file=fl,
                        macro_f1=f1_score(y, p, labels=sorted(set(y.tolist())), average="macro", zero_division=0),
                        fpr=(p[y == 0] > 0).mean(), lf=(p[y == 3] > 0).mean() if (y == 3).any() else np.nan))
R = pd.DataFrame(res)
rows_out, pv = [], []
for a in sorted(R.alpha.unique()):
    b = R[(R.set == "base") & (R.alpha == a)].groupby("seed")[["macro_f1", "fpr", "lf"]].mean()
    n = R[(R.set == "peers") & (R.alpha == a)].groupby("seed")[["macro_f1", "fpr", "lf"]].mean()
    dlt = n - b
    for m in ["fpr", "macro_f1", "lf"]:
        x = dlt[m].dropna()
        p = wilcoxon(x).pvalue if (x != 0).any() else 1.0
        rows_out.append((a, m, x.mean(), int((x < 0).sum()) if m == "fpr" else int((x > 0).sum()), len(x), p))
        pv.append(p)


def holm(p):
    p = np.asarray(p)
    o = np.argsort(p)
    adj = np.empty(len(p))
    run = 0
    for i, k in enumerate(o):
        run = max(run, (len(p) - i) * p[k])
        adj[k] = min(1, run)
    return adj


adj = holm(pv)
L = ["# Fashion-MNIST transfer: peer features vs base (per-seed means, 10 seeds, Wilcoxon, Holm over 9 tests)", "",
     "| alpha | metric | mean difference (peers - base) | seeds improved | p | Holm p |", "|---|---|---|---|---|---|"]
for (a, m, mu, k, n, p), q in zip(rows_out, adj):
    L.append(f"| {a} | {m} | {mu:+.4f} | {k}/{n} | {p:.4f} | {q:.4f} |")

# Holm over the study's key claims, using the p-values reported in overnight_results.md (bounds entered as 0.001, which is conservative)
claims = [("Class-aware vs hard binary, alpha 0.1 (15/18 seeds)", 0.001), ("Class-aware vs soft binary, alpha 0.1", 0.001),
          ("Soft vs hard binary, alpha 0.1", 0.93), ("Class-aware vs binary, alpha 100 (class-aware worse)", 0.019),
          ("Persistence k=2/3 lowers recall", 0.001), ("Single+decayed vs single-round, macro-F1", 0.0009),
          ("Single+decayed vs single-round, false accusations", 0.001), ("Decayed alone vs single-round (worse)", 0.001),
          ("Peer features macro-F1 alpha 0.1 (MNIST CV)", 0.0018), ("Peer features macro-F1 alpha 0.5 (MNIST CV)", 0.0085),
          ("Peer features label-flip recall alpha 0.1 (MNIST CV)", 0.0799)]
ca = holm([c[1] for c in claims])
L += ["", "# Holm correction over the study's key claims (reported p-values; '< 0.001' entered as 0.001, so adjusted values are conservative)", "",
      "| claim | reported p | Holm-adjusted p | significant at 0.05 |", "|---|---|---|---|"]
for (n, p), q in zip(claims, ca):
    L.append(f"| {n} | {p} | {q:.4f} | {'yes' if q < 0.05 else 'no'} |")
(OUT / "fmnist_peer_significance.md").write_text("\n".join(L), encoding="utf8")
print("\n".join(L))
