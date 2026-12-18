"""Detector cost: server time per round for feature extraction + classifier, at several federation sizes and model sizes."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import glob
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import RandomForestClassifier

from fl import features as F
from fl.features import FEATURES

root = Path(__file__).resolve().parents[3]
tr = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / "data/logs/logs2/*.csv")))], ignore_index=True)
cols = FEATURES
rf = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, random_state=0, n_jobs=1).fit(tr[cols].values, tr.label.values)
torch.manual_seed(0)
rows = []
for n, P in [(20, 18_378), (100, 18_378), (100, 1_000_000), (1000, 1_000_000)]:
    # the feature code slices the last 5,130 entries as the output layer, so P must be >= 5,130
    D = torch.randn(n, P)
    prev = torch.randn(n, P)
    F.round_features(D, prev)  # warm up
    t0 = time.perf_counter(); X = F.round_features(D, prev); tf = time.perf_counter() - t0
    t0 = time.perf_counter(); rf.predict_proba(X); tp = time.perf_counter() - t0
    mb = D.numel() * 4 / 2**20
    rows.append(dict(clients=n, params=P, update_matrix_MB=round(mb, 1), feature_sec=round(tf, 3), classifier_sec=round(tp, 3),
                     total_sec=round(tf + tp, 3)))
R = pd.DataFrame(rows)
print(R.to_markdown(index=False))
R.to_csv(root / "results/offline/detector_cost.csv", index=False)
# context: wall time of one FL round of the pilot (20 clients) was about 16 s on one CPU thread
