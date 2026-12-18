"""Stress audits with the MNIST-trained demo model on out-of-distribution logs (client-level review flags)."""
import glob
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from detector import features_from_updates

ROOT = Path(__file__).resolve().parents[2]
rf = joblib.load(ROOT / "data/cache/demo_model.joblib")
cls = np.array(rf.classes_)
for d in ["logs_fmnist", "logs_strength", "logs_samples", "logs_fedsize", "logs_large"]:
    rows = []
    for f in sorted(glob.glob(str(ROOT / "data" / "logs" / d / "*.npz"))):
        try:
            c = pd.read_csv(f[:-4] + ".csv").sort_values(["round", "client"])
            F = features_from_updates(np.load(f)["updates"])
        except Exception as e:
            continue
        X = F[c["round"].values - 1, c["client"].values]
        P = rf.predict_proba(X)
        pred = cls[P.argmax(1)]
        pred[P.max(1) < 0.5] = -1
        y = c.label.values
        c = c.assign(acc=(pred > 0).astype(int))
        c["flag"] = c.groupby("client").acc.rolling(3, min_periods=1).sum().reset_index(level=0, drop=True) >= 2
        cl = c.groupby("client").agg(flag=("flag", "mean"), att=("label", "max"))
        fl, at = cl.flag > 0.5, cl.att > 0
        rows.append(dict(alpha=c.alpha.iloc[0], honest_accused=(pred[y == 0] > 0).mean(),
                         caught=(pred[y > 0] > 0).mean() if (y > 0).any() else np.nan,
                         tp=int((fl & at).sum()), fp=int((fl & ~at).sum()), fn=int((~fl & at).sum())))
    if rows:
        R = pd.DataFrame(rows)
        g = R.groupby("alpha").agg(n=("tp", "size"), honest_accused=("honest_accused", "mean"), caught=("caught", "mean"),
                                   tp=("tp", "sum"), fp=("fp", "sum"), fn=("fn", "sum"))
        print("##", d)
        print(g.round(3).to_string(), flush=True)
