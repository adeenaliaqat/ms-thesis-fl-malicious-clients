"""Checks the detector CLI: feature parity with the logged CSVs, and held-out audits of every seed-0 grid run."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))  # src/ on the import path
import glob
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from detector import NAMES, features_from_updates
from fl.features import FEATURES

ROOT = Path(__file__).resolve().parents[2]
rf = joblib.load(ROOT / "data/cache/demo_model.joblib")

f0 = sorted(glob.glob(str(ROOT / "data/logs/logs_grid/*s0.npz")))[0]
c = pd.read_csv(f0[:-4] + ".csv").sort_values(["round", "client"])
F = features_from_updates(np.load(f0)["updates"])
got = F[c["round"].values - 1, c["client"].values][:, :6]
want = c[FEATURES].values
err = np.abs(got - want).max(0)
print("feature parity (max abs diff per feature, float16 storage):", np.round(err, 4))

rows = []
for f in sorted(glob.glob(str(ROOT / "data/logs/logs_grid/*s0.npz"))):
    c = pd.read_csv(f[:-4] + ".csv").sort_values(["round", "client"])
    R, N = int(c["round"].max()), int(c.client.max()) + 1
    F = features_from_updates(np.load(f)["updates"])
    X = F[c["round"].values - 1, c["client"].values]
    P = rf.predict_proba(X)
    cls = list(rf.classes_)
    pred = np.array(cls)[P.argmax(1)]
    pred[P.max(1) < 0.5] = -1
    y = c.label.values
    acc = (pred > 0).astype(int)
    c = c.assign(acc=acc)
    run = c.groupby("client").acc.rolling(3, min_periods=1).sum().reset_index(level=0, drop=True)
    c["flag"] = run >= 2
    cl = c.groupby("client").agg(flag=("flag", "mean"), att=("label", "max"))
    fl, at = cl.flag > 0.5, cl.att > 0
    rows.append(dict(alpha=c.alpha.iloc[0], frac=c.frac.iloc[0], sched=c.schedule.iloc[0],
                     honest_accused=(pred[y == 0] > 0).mean(), caught=(pred[y > 0] > 0).mean(),
                     typed=(pred[y > 0] == y[y > 0]).mean(),
                     client_tp=int((fl & at).sum()), client_fp=int((fl & ~at).sum()), client_fn=int((~fl & at).sum())))
R_ = pd.DataFrame(rows)
R_.to_csv(ROOT / "results/detector/detector_check_runs.csv", index=False)
g = R_.groupby("alpha").agg(honest_accused=("honest_accused", "mean"), caught=("caught", "mean"), typed=("typed", "mean"),
                            tp=("client_tp", "sum"), fp=("client_fp", "sum"), fn=("client_fn", "sum"))
print(g.round(3).to_string())
tot = R_[["client_tp", "client_fp", "client_fn"]].sum()
print("client-level review flags over 27 held-out runs:", tot.to_dict(),
      "precision %.3f recall %.3f" % (tot.client_tp / (tot.client_tp + tot.client_fp), tot.client_tp / (tot.client_tp + tot.client_fn)))
print(R_.groupby("sched")[["honest_accused", "caught", "typed"]].mean().round(3).to_string())
