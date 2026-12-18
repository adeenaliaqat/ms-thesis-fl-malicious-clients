"""Full-grid open-loop logs with raw updates saved (float16), for MNIST or Fashion-MNIST.

python generate_runs.py --dataset mnist --alpha 0.1 --frac 0.3 --schedule switch --seed 0
Writes <out>/<name>.csv (features + labels) and <out>/<name>.npz (raw updates, shape rounds x clients x params, float16).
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
from fl.data import load_fmnist, load_mnist
from fl.features import FEATURES, round_features
from fl.models import SmallCNN
from fl.sim import run_fedavg

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", choices=["mnist", "fmnist"], default="mnist")
ap.add_argument("--alpha", type=float, required=True)
ap.add_argument("--frac", type=float, required=True)
ap.add_argument("--schedule", choices=["static", "switch", "alternate"], required=True)
ap.add_argument("--seed", type=int, required=True)
ap.add_argument("--clients", type=int, default=20)
ap.add_argument("--rounds", type=int, default=20)
ap.add_argument("--local_epochs", type=int, default=2)
ap.add_argument("--samples", type=int, default=600)
ap.add_argument("--out", required=True)
ap.add_argument("--noise_mult", type=float, default=2.0)
ap.add_argument("--stealth_z", type=float, default=1.0)
ap.add_argument("--tag", default="")
a = ap.parse_args()
root = Path(__file__).resolve().parents[3]
out = root / a.out
out.mkdir(parents=True, exist_ok=True)
name = f"{a.dataset}_a{a.alpha:g}_f{a.frac:g}_{a.schedule}_s{a.seed}" + (f"_{a.tag}" if a.tag else "")
if (out / f"{name}.csv").exists():
    print("exists", name)
    raise SystemExit(0)
t0 = time.time()
train, test = (load_fmnist if a.dataset == "fmnist" else load_mnist)(str(root / "data"))
att = Attacker(make_schedule(a.clients, a.frac, a.rounds, a.schedule, a.seed, design="v3"), seed=a.seed, src_mode="auto",
               noise_mult=a.noise_mult, stealth_z=a.stealth_z)
rows, st, raw = [], {"prev": None}, []


def on_round(r, chosen, deltas):
    D = torch.stack(deltas)
    Fm = round_features(D, st["prev"])
    st["prev"] = D.clone()
    raw.append(D.numpy().astype(np.float16))
    for i, c in enumerate(chosen):
        rows.append(dict(dataset=a.dataset, alpha=a.alpha, frac=a.frac, schedule=a.schedule, seed=a.seed, round=r, client=int(c),
                         label=att.label(c, r), lf_flipped=att.flipped.get((int(c), r), -1), **dict(zip(FEATURES, Fm[i].tolist()))))


_, hist, _ = run_fedavg(SmallCNN, train, test, n_clients=a.clients, rounds=a.rounds, local_epochs=a.local_epochs, alpha=a.alpha,
                        samples_per_client=a.samples, seed=a.seed, attack_fn=att, on_round=on_round, log=lambda s: None)
df = pd.DataFrame(rows)
df["global_acc"] = df["round"].map({h["round"]: h["test_acc"] for h in hist})
np.savez(out / f"{name}.npz", updates=np.stack(raw))
(out / f"{name}.json").write_text(json.dumps(dict(vars(a), sec=time.time() - t0, final_acc=hist[-1]["test_acc"]), indent=2))
df.to_csv(out / f"{name}.csv", index=False)   # written last: its existence marks a complete run
print(name, f"{time.time()-t0:.0f}s final acc {hist[-1]['test_acc']:.3f}", flush=True)
