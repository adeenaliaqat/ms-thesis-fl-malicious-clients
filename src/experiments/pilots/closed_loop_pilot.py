"""Closed-loop pilot: does acting on attribution help the global model?

python closed_loop_pilot.py --condition classaware --seeds 10 11 12
Conditions: clean (no attackers), none (plain FedAvg), median, binary (detect and exclude),
            classaware (exclude sign/noise, down-weight label flip), oracle (exclude true attackers).
The attributor is trained on the open-loop pilot logs (seeds 0-4, 20% attackers); closed-loop runs use
different seeds (so different partitions and attackers) and 30% attackers, a mild distribution shift.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import argparse
import glob
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import RandomForestClassifier

from fl.attacks import BENIGN, LABEL, NOISE, SIGN, Attacker, make_schedule
from fl.data import load_mnist
from fl.features import FEATURES, round_features
from fl.models import SmallCNN
from fl.sim import run_fedavg

ap = argparse.ArgumentParser()
ap.add_argument("--condition", required=True, choices=["clean", "none", "median", "binary", "classaware", "oracle"])
ap.add_argument("--seeds", type=int, nargs="+", default=[10, 11, 12])
ap.add_argument("--alpha", type=float, default=0.1)
ap.add_argument("--frac", type=float, default=0.3)
ap.add_argument("--clients", type=int, default=20)
ap.add_argument("--rounds", type=int, default=20)
ap.add_argument("--local_epochs", type=int, default=2)
ap.add_argument("--samples", type=int, default=600)
ap.add_argument("--lf_weight", type=float, default=0.25)
ap.add_argument("--out", default="data/logs/closed")
a = ap.parse_args()
root = Path(__file__).resolve().parents[3]
out = root / a.out
out.mkdir(parents=True, exist_ok=True)

cols = FEATURES + [f"ema_{f}" for f in FEATURES]
rf4 = rf2 = None
if a.condition in ("binary", "classaware"):
    tr = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / "data/logs/pilot/*.csv")))], ignore_index=True)
    tr = tr.sort_values(["alpha", "schedule", "seed", "client", "round"])
    g = tr.groupby(["alpha", "schedule", "seed", "client"])
    for f in FEATURES:
        tr[f"ema_{f}"] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
    X = tr[cols].values
    kw = dict(n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=1)
    rf4 = RandomForestClassifier(**kw).fit(X, tr.label.values)
    rf2 = RandomForestClassifier(**kw).fit(X, (tr.label.values > 0).astype(int))

train, test = load_mnist(str(root / "data"))
for seed in a.seeds:
    name = f"{a.condition}_s{seed}"
    if (out / f"{name}.json").exists():
        continue
    t0 = time.time()
    if a.condition == "clean":
        att = None
    else:
        att = Attacker(make_schedule(a.clients, a.frac, a.rounds, "switch", seed), seed=seed)
    st = {"prev": None, "ema": None}
    stats = dict(benign_total=0, benign_excl=0, att_total=0, att_excl=0, att_down=0)

    def aggregate(r, chosen, deltas):
        D = torch.stack(deltas)
        if a.condition in ("none", "clean"):
            return D.mean(0)
        if a.condition == "median":
            return D.median(0).values
        truth = np.array([att.label(c, r) for c in chosen])
        w = np.ones(len(chosen))
        if a.condition == "oracle":
            w[truth != BENIGN] = 0.0
        else:
            F = round_features(D, st["prev"])
            st["prev"] = D.clone()
            st["ema"] = F if st["ema"] is None else 0.7 * st["ema"] + 0.3 * F
            X = np.concatenate([F, st["ema"]], 1)
            if a.condition == "binary":
                w[rf2.predict(X) == 1] = 0.0
            else:
                p = rf4.predict(X)
                w[(p == SIGN) | (p == NOISE)] = 0.0
                w[p == LABEL] = a.lf_weight
        b, m = truth == BENIGN, truth != BENIGN
        stats["benign_total"] += int(b.sum()); stats["benign_excl"] += int((w[b] == 0).sum())
        stats["att_total"] += int(m.sum()); stats["att_excl"] += int((w[m] == 0).sum()); stats["att_down"] += int((w[m] < 1).sum())
        if w.sum() == 0:
            return torch.zeros_like(D[0])
        return (torch.as_tensor(w, dtype=D.dtype).unsqueeze(1) * D).sum(0) / w.sum()

    _, hist, _ = run_fedavg(SmallCNN, train, test, n_clients=a.clients, rounds=a.rounds, local_epochs=a.local_epochs,
                            alpha=a.alpha, samples_per_client=a.samples, seed=seed, attack_fn=att,
                            aggregate_fn=aggregate, log=lambda s: None)
    res = dict(condition=a.condition, seed=seed, alpha=a.alpha, frac=a.frac, sec=time.time() - t0,
               acc=[h["test_acc"] for h in hist], final_acc=hist[-1]["test_acc"],
               mean_last5=float(np.mean([h["test_acc"] for h in hist[-5:]])),
               benign_excl_rate=stats["benign_excl"] / max(stats["benign_total"], 1),
               attacker_excl_rate=stats["att_excl"] / max(stats["att_total"], 1),
               attacker_downweight_or_excl_rate=stats["att_down"] / max(stats["att_total"], 1))
    (out / f"{name}.json").write_text(json.dumps(res, indent=2))
    print(name, f"final {res['final_acc']:.3f} last5 {res['mean_last5']:.3f} benign_excl {res['benign_excl_rate']:.3f} "
          f"att_excl {res['attacker_excl_rate']:.3f} ({res['sec']:.0f}s)", flush=True)
