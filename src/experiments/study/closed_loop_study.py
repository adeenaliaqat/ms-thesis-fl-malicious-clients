"""Closed-loop experiment 2 (harder attacks, targeted-harm metric, two heterogeneity levels).

python closed_loop_study.py --condition classaware --alpha 0.1 --seeds 10 11 12 13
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

from fl.attacks import BENIGN, LABEL, NOISE, SIGN, STEALTH, Attacker, make_schedule
from fl.data import load_mnist
from fl.features import FEATURES, round_features
from fl.models import SmallCNN
from fl.sim import run_fedavg

ap = argparse.ArgumentParser()
ap.add_argument("--condition", required=True, choices=["clean", "none", "median", "binary", "binary_soft", "classaware", "oracle"])
ap.add_argument("--alpha", type=float, required=True)
ap.add_argument("--seeds", type=int, nargs="+", default=[10, 11, 12, 13])
ap.add_argument("--frac", type=float, default=0.3)
ap.add_argument("--clients", type=int, default=20)
ap.add_argument("--rounds", type=int, default=20)
ap.add_argument("--local_epochs", type=int, default=2)
ap.add_argument("--samples", type=int, default=600)
ap.add_argument("--lf_weight", type=float, default=0.25)
ap.add_argument("--out", default="data/logs/closed2")
a = ap.parse_args()
root = Path(__file__).resolve().parents[3]
out = root / a.out
out.mkdir(parents=True, exist_ok=True)

cols = FEATURES + [f"ema_{f}" for f in FEATURES]
rf5 = rf2 = None
if a.condition in ("binary", "binary_soft", "classaware"):
    tr = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / "data/logs/logs2/*.csv")))], ignore_index=True)
    tr = tr.sort_values(["alpha", "schedule", "seed", "client", "round"])
    g = tr.groupby(["alpha", "schedule", "seed", "client"])
    for f in FEATURES:
        tr[f"ema_{f}"] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
    X = tr[cols].values
    kw = dict(n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=1)
    rf5 = RandomForestClassifier(**kw).fit(X, tr.label.values)
    rf2 = RandomForestClassifier(**kw).fit(X, (tr.label.values > 0).astype(int))

train, test = load_mnist(str(root / "data"))
for seed in a.seeds:
    name = f"{a.condition}_a{a.alpha:g}_s{seed}"
    if (out / f"{name}.json").exists():
        continue
    t0 = time.time()
    att = None if a.condition == "clean" else Attacker(make_schedule(a.clients, a.frac, a.rounds, "switch", seed, design="v2"),
                                                        seed=seed, src_mode="auto")
    st = {"prev": None, "ema": None}
    stats = dict(benign_total=0, benign_excl=0, att_total=0, att_excl=0, att_down=0)
    by_type = {}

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
            elif a.condition == "binary_soft":
                w[rf2.predict(X) == 1] = a.lf_weight
            else:
                p = rf5.predict(X)
                w[(p == SIGN) | (p == NOISE) | (p == STEALTH)] = 0.0
                w[p == LABEL] = a.lf_weight
        b, m = truth == BENIGN, truth != BENIGN
        stats["benign_total"] += int(b.sum()); stats["benign_excl"] += int((w[b] == 0).sum()); stats["benign_down"] = stats.get("benign_down", 0) + int((w[b] < 1).sum())
        stats["att_total"] += int(m.sum()); stats["att_excl"] += int((w[m] == 0).sum()); stats["att_down"] += int((w[m] < 1).sum())
        for t in set(truth[m].tolist()):
            k = by_type.setdefault(int(t), [0, 0])
            k[0] += int((truth == t).sum()); k[1] += int(((truth == t) & (w < 1)).sum())
        if w.sum() == 0:
            return torch.zeros_like(D[0])
        return (torch.as_tensor(w, dtype=D.dtype).unsqueeze(1) * D).sum(0) / w.sum()

    _, hist, _ = run_fedavg(SmallCNN, train, test, n_clients=a.clients, rounds=a.rounds, local_epochs=a.local_epochs,
                            alpha=a.alpha, samples_per_client=a.samples, seed=seed, attack_fn=att,
                            aggregate_fn=aggregate, log=lambda s: None)
    flips = {}
    if att is not None:
        for (c, r), s in att.flip_src.items():
            flips[s] = flips.get(s, 0) + att.flipped[(c, r)]
    res = dict(condition=a.condition, seed=seed, alpha=a.alpha, frac=a.frac, sec=time.time() - t0,
               acc=[h["test_acc"] for h in hist], recall=[h["recall"] for h in hist], final_acc=hist[-1]["test_acc"],
               mean_last5=float(np.mean([h["test_acc"] for h in hist[-5:]])), flip_sources=flips,
               benign_excl_rate=stats["benign_excl"] / max(stats["benign_total"], 1),
               benign_excl_or_down_rate=stats.get("benign_down", 0) / max(stats["benign_total"], 1),
               attacker_excl_rate=stats["att_excl"] / max(stats["att_total"], 1),
               attacker_downweight_or_excl_rate=stats["att_down"] / max(stats["att_total"], 1),
               by_type={str(k): v for k, v in by_type.items()})
    (out / f"{name}.json").write_text(json.dumps(res, indent=2))
    print(name, f"last5 {res['mean_last5']:.3f} benign_excl {res['benign_excl_rate']:.3f} att_excl {res['attacker_excl_rate']:.3f} "
          f"({res['sec']:.0f}s)", flush=True)
