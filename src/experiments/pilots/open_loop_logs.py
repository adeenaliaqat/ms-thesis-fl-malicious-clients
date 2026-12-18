"""Open-loop logs for experiment 2: four attack types incl. a colluding stealthy pair, 30% attackers,
label-flip attackers attack the class they hold. Used to train the 5-class attributor.

python open_loop_logs.py --alphas 0.1 --schedules static --seeds 0 1
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import argparse
import time
from pathlib import Path

import pandas as pd
import torch

from fl.attacks import Attacker, make_schedule
from fl.data import load_mnist
from fl.features import FEATURES, round_features
from fl.models import SmallCNN
from fl.sim import run_fedavg

ap = argparse.ArgumentParser()
ap.add_argument("--alphas", type=float, nargs="+", default=[0.1, 100])
ap.add_argument("--schedules", nargs="+", default=["static", "switch"])
ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3])
ap.add_argument("--clients", type=int, default=20)
ap.add_argument("--rounds", type=int, default=20)
ap.add_argument("--local_epochs", type=int, default=2)
ap.add_argument("--samples", type=int, default=600)
ap.add_argument("--frac", type=float, default=0.3)
ap.add_argument("--out", default="data/logs/logs2")
a = ap.parse_args()
root = Path(__file__).resolve().parents[3]
out = root / a.out
out.mkdir(parents=True, exist_ok=True)
train, test = load_mnist(str(root / "data"))
for alpha in a.alphas:
    for kind in a.schedules:
        for seed in a.seeds:
            name = f"a{alpha:g}_{kind}_s{seed}"
            if (out / f"{name}.csv").exists():
                continue
            t0 = time.time()
            att = Attacker(make_schedule(a.clients, a.frac, a.rounds, kind, seed, design="v2"), seed=seed, src_mode="auto")
            rows, st = [], {"prev": None}

            def on_round(r, chosen, deltas):
                D = torch.stack(deltas)
                F = round_features(D, st["prev"])
                st["prev"] = D.clone()
                for i, c in enumerate(chosen):
                    rows.append(dict(alpha=alpha, schedule=kind, seed=seed, round=r, client=int(c), label=att.label(c, r),
                                     lf_flipped=att.flipped.get((int(c), r), -1), **dict(zip(FEATURES, F[i].tolist()))))

            run_fedavg(SmallCNN, train, test, n_clients=a.clients, rounds=a.rounds, local_epochs=a.local_epochs,
                       alpha=alpha, samples_per_client=a.samples, seed=seed, attack_fn=att, on_round=on_round,
                       log=lambda s: None)
            pd.DataFrame(rows).to_csv(out / f"{name}.csv", index=False)
            print(name, f"{time.time()-t0:.0f}s", flush=True)
