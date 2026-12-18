"""Level 1 detector prototype: offline audit of logged federated updates.

Usage:
  python detector.py train  --logs runs/logs/logs_grid --out model.joblib [--exclude-seed 0]
  python detector.py audit  --updates run.npz --model model.joblib --out report.csv [--truth run.csv] [--abstain 0.5]

The detector only sees the update matrices (rounds x clients x parameters). It never blocks anyone:
it writes a per-client, per-round report with class probabilities and an 'uncertain' flag for human review.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))  # code/ on the import path
import argparse
import glob
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import RandomForestClassifier

from fl.features import FEATURES, round_features

NAMES = ["benign", "sign_flip", "noise", "label_flip", "stealth"]
EMA = ["ema_" + f for f in FEATURES]


def features_from_updates(U, alpha=0.3):
    R, N, _ = U.shape
    F_ = np.zeros((R, N, len(FEATURES)), np.float32)
    prev = None
    for r in range(R):
        D = torch.from_numpy(U[r].astype(np.float32))
        F_[r] = round_features(D, prev)
        prev = D
    E = np.zeros_like(F_)
    E[0] = F_[0]
    for r in range(1, R):
        E[r] = alpha * F_[r] + (1 - alpha) * E[r - 1]
    return np.concatenate([F_, E], 2)


def cmd_train(a):
    X, y = [], []
    for f in sorted(glob.glob(str(Path(a.logs) / "*.npz"))):
        c = pd.read_csv(f[:-4] + ".csv")
        if a.exclude_seed is not None and int(c.seed.iloc[0]) == a.exclude_seed:
            continue
        U = np.load(f)["updates"]
        feats = features_from_updates(U)
        c = c.sort_values(["round", "client"])
        X.append(feats[c["round"].values - 1, c["client"].values])
        y.append(c.label.values)
    X, y = np.concatenate(X), np.concatenate(y)
    rf = RandomForestClassifier(n_estimators=150, min_samples_leaf=3, class_weight="balanced",
                                random_state=0, n_jobs=-1).fit(X, y)
    joblib.dump(rf, a.out)
    print(f"trained on {len(y)} client-rounds -> {a.out}")


def cmd_audit(a):
    rf = joblib.load(a.model)
    U = np.load(a.updates)["updates"]
    R, N, _ = U.shape
    feats = features_from_updates(U)
    P = rf.predict_proba(feats.reshape(R * N, -1))
    cls = list(rf.classes_)
    rep = pd.DataFrame({"round": np.repeat(np.arange(1, R + 1), N), "client": np.tile(np.arange(N), R)})
    for k, c in enumerate(cls):
        rep[f"p_{NAMES[c]}"] = P[:, k]
    top = P.argmax(1)
    rep["predicted"] = [NAMES[cls[i]] for i in top]
    rep["confidence"] = P.max(1)
    rep.loc[rep.confidence < a.abstain, "predicted"] = "uncertain"
    # a client is flagged for review if it is accused in at least `persist` of the last 3 rounds
    acc = (rep.predicted.isin(NAMES[1:])).astype(int).values.reshape(R, N)
    run = np.array([acc[max(0, r - 2):r + 1].sum(0) for r in range(R)])
    rep["flag_for_review"] = (run >= a.persist).reshape(-1)
    rep.to_csv(a.out, index=False)
    last = rep[rep["round"] == R]
    print(f"{R} rounds x {N} clients. Final-round predictions:")
    print(last.predicted.value_counts().to_string())
    print("clients flagged for review:", sorted(rep[rep.flag_for_review].client.unique().tolist()))
    if a.truth:
        t = pd.read_csv(a.truth)[["round", "client", "label"]]
        m = rep.merge(t, on=["round", "client"])
        m["truth"] = m.label.map(dict(enumerate(NAMES)))
        att = m.label > 0
        print(f"\nAgainst ground truth: honest accused {((m.predicted.isin(NAMES[1:])) & ~att).sum() / (~att).sum():.1%}, "
              f"attackers caught {((m.predicted.isin(NAMES[1:])) & att).sum() / att.sum():.1%}, "
              f"typed correctly {(m.predicted == m.truth)[att].mean():.1%}")
        fl = m.groupby("client").flag_for_review.mean() > 0.5
        truth_att = m.groupby("client").label.max() > 0
        print(f"Clients flagged (majority of rounds): {sorted(fl[fl].index.tolist())}; true attackers: {sorted(truth_att[truth_att].index.tolist())}")


def main():
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    t = s.add_parser("train")
    t.add_argument("--logs", required=True)
    t.add_argument("--out", required=True)
    t.add_argument("--exclude-seed", type=int, default=None)
    t.set_defaults(fn=cmd_train)
    u = s.add_parser("audit")
    u.add_argument("--updates", required=True)
    u.add_argument("--model", required=True)
    u.add_argument("--out", required=True)
    u.add_argument("--truth")
    u.add_argument("--abstain", type=float, default=0.5)
    u.add_argument("--persist", type=int, default=2)
    u.set_defaults(fn=cmd_audit)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
