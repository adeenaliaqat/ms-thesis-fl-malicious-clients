"""Week 1: run FedAvg on MNIST and time it, to size the rest of the thesis experiments.

python timing_check.py --rounds 5            # quick timing
python timing_check.py --rounds 40 --alpha 0.5
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import argparse
import json
import time
from pathlib import Path

import torch

from fl.data import load_mnist
from fl.models import SmallCNN
from fl.sim import run_fedavg

ap = argparse.ArgumentParser()
ap.add_argument("--rounds", type=int, default=5)
ap.add_argument("--clients", type=int, default=40)
ap.add_argument("--alpha", type=float, default=0.5)
ap.add_argument("--local_epochs", type=int, default=4)
ap.add_argument("--samples", type=int, default=1500)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--tag", default="timing")
a = ap.parse_args()

root = Path(__file__).resolve().parents[3]
train, test = load_mnist(str(root / "data"))
n_params = sum(p.numel() for p in SmallCNN().parameters())
t0 = time.time()
_, hist, _ = run_fedavg(SmallCNN, train, test, n_clients=a.clients, rounds=a.rounds, local_epochs=a.local_epochs,
                        alpha=a.alpha, samples_per_client=a.samples, seed=a.seed)
total = time.time() - t0
out = dict(args=vars(a), params=n_params, threads=torch.get_num_threads(), total_sec=total,
           mean_round_sec=sum(h["sec"] for h in hist) / len(hist), final_acc=hist[-1]["test_acc"], history=hist)
(root / "results").mkdir(exist_ok=True)
(root / "results" / f"week1_{a.tag}.json").write_text(json.dumps(out, indent=2))
print(f"\nparams {n_params}, total {total:.0f}s, mean round {out['mean_round_sec']:.1f}s, final acc {out['final_acc']:.4f}")
