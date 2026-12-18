"""Summarise closed-loop pilot: python closed_loop_pilot1_analysis.py"""
import glob
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[3]
R = [json.load(open(f)) for f in sorted(glob.glob(str(root / "data/logs/closed/*.json")))]
df = pd.DataFrame(R)
order = ["clean", "none", "median", "binary", "classaware", "oracle"]
rows = []
for c in order:
    d = df[df.condition == c]
    if d.empty:
        continue
    f = lambda col: f"{d[col].mean():.3f} ± {d[col].std(ddof=0):.3f}"
    rows.append(dict(condition=c, seeds=len(d), final_acc=f("final_acc"), mean_last5_acc=f("mean_last5"),
                     benign_excluded=(f("benign_excl_rate") if c in ("binary", "classaware", "oracle") else "-"),
                     attacker_excluded=(f("attacker_excl_rate") if c in ("binary", "classaware", "oracle") else "-"),
                     attacker_excl_or_downweighted=(f("attacker_downweight_or_excl_rate") if c in ("binary", "classaware", "oracle") else "-")))
T = pd.DataFrame(rows)
clean = df[df.condition == "clean"].mean_last5.mean() if (df.condition == "clean").any() else np.nan
none = df[df.condition == "none"].mean_last5.mean() if (df.condition == "none").any() else np.nan
md = ["# Closed-loop pilot (alpha 0.1, 30% attackers, switch after round 10, seeds 10-12)", "", T.to_markdown(index=False), "",
      f"Mean accuracy over last 5 rounds: clean {clean:.3f}, no defence {none:.3f}, harm of the attack = {clean - none:.3f}."]
(root / "results/pilots/closed_results.md").write_text("\n".join(md))
print("\n".join(md))

fig, ax = plt.subplots(figsize=(5.5, 3.3))
for c in order:
    d = df[df.condition == c]
    if d.empty:
        continue
    A = np.array(list(d.acc))
    ax.plot(range(1, A.shape[1] + 1), A.mean(0), label=c, lw=1.6)
ax.axvline(10.5, color="k", ls=":", lw=1)
ax.set_xlabel("round"); ax.set_ylabel("global test accuracy"); ax.grid(alpha=.3); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(root / "results/pilots/closed_accuracy.png", dpi=200)
