"""Pilot: log per-client per-round update features under static and switching attackers.

python open_loop_pilot.py --alphas 100 0.1 --schedules static switch --seeds 0 1 2 3 4
Writes data/logs/pilot/<alpha>_<schedule>_s<seed>.csv and data/logs/pilot/summary.json
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from fl.attacks import Attacker, make_schedule
from fl.data import load_mnist
from fl.features import FEATURES, round_features
from fl.models import SmallCNN
from fl.sim import run_fedavg

ap = argparse.ArgumentParser()
ap.add_argument("--alphas", type=float, nargs="+", default=[100, 0.1])
ap.add_argument("--schedules", nargs="+", default=["static", "switch"])
ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
ap.add_argument("--clients", type=int, default=20)
ap.add_argument("--rounds", type=int, default=20)
ap.add_argument("--local_epochs", type=int, default=2)
ap.add_argument("--samples", type=int, default=600)
ap.add_argument("--frac", type=float, default=0.2)
ap.add_argument("--out", default="data/logs/pilot")
a = ap.parse_args()

root = Path(__file__).resolve().parents[3]
out = root / a.out
out.mkdir(parents=True, exist_ok=True)
train, test = load_mnist(str(root / "data"))
summary = []
t_all = time.time()
for alpha in a.alphas:
    for kind in a.schedules:
        for seed in a.seeds:
            name = f"a{alpha:g}_{kind}_s{seed}"
            if (out / f"{name}.csv").exists():
                continue
            t0 = time.time()
            sched = make_schedule(a.clients, a.frac, a.rounds, kind, seed)
            att = Attacker(sched, seed=seed)
            rows, state = [], {"prev": None}

            def on_round(r, chosen, deltas):
                D = torch.stack(deltas)
                F = round_features(D, state["prev"])
                state["prev"] = D.clone()
                for i, c in enumerate(chosen):
                    rows.append(dict(alpha=alpha, schedule=kind, seed=seed, round=r, client=int(c),
                                     label=att.label(c, r), lf_flipped=att.flipped.get((int(c), r), -1),
                                     **dict(zip(FEATURES, F[i].tolist()))))

            _, hist, _ = run_fedavg(SmallCNN, train, test, n_clients=a.clients, rounds=a.rounds,
                                    local_epochs=a.local_epochs, alpha=alpha, samples_per_client=a.samples,
                                    seed=seed, attack_fn=att, on_round=on_round, log=lambda s: None)
            df = pd.DataFrame(rows)
            df["global_acc"] = df["round"].map({h["round"]: h["test_acc"] for h in hist})
            df.to_csv(out / f"{name}.csv", index=False)
            summary.append(dict(run=name, sec=time.time() - t0, final_acc=hist[-1]["test_acc"]))
            print(f"{name}: {time.time()-t0:.0f}s final acc {hist[-1]['test_acc']:.3f}", flush=True)
(out / "summary.json").write_text(json.dumps(dict(total_sec=time.time() - t_all, args=vars(a), runs=summary), indent=2))
print("done", f"{time.time()-t_all:.0f}s")
