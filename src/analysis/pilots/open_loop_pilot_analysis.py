"""Analyse pilot logs: compare history designs for attack attribution (leave-one-seed-out).

python open_loop_pilot_analysis.py --runs data/logs/pilot --out results/pilots/open_loop
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import argparse
import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from fl.features import FEATURES

ap = argparse.ArgumentParser()
ap.add_argument("--runs", default="data/logs/pilot")
ap.add_argument("--out", default="results/pilots/open_loop")
ap.add_argument("--rounds", type=int, default=20)
a = ap.parse_args()
root = Path(__file__).resolve().parents[3]
out = root / a.out
out.mkdir(parents=True, exist_ok=True)

df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / a.runs / "*.csv")))], ignore_index=True)
df = df.sort_values(["alpha", "schedule", "seed", "client", "round"]).reset_index(drop=True)
g = df.groupby(["alpha", "schedule", "seed", "client"])
VIEWS = {"B1 single-round": lambda s: s,
         "short window (3)": lambda s: s.rolling(3, min_periods=1).mean(),
         "B2 cumulative": lambda s: s.expanding().mean(),
         "P decayed (0.7)": lambda s: s.ewm(alpha=0.3, adjust=False).mean()}
cols = {}
for v, fn in VIEWS.items():
    cols[v] = [f"{v}|{f}" for f in FEATURES]
    for f in FEATURES:
        df[f"{v}|{f}"] = g[f].transform(fn)

half = a.rounds // 2
seeds = sorted(df.seed.unique())
pred = {v: np.full(len(df), -1) for v in VIEWS}
for s in seeds:
    tr, te = (df.seed != s).values, (df.seed == s).values
    for v in VIEWS:
        rf = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, class_weight="balanced",
                                    random_state=0, n_jobs=2)
        rf.fit(df.loc[tr, cols[v]].values, df.loc[tr, "label"].values)
        pred[v][te] = rf.predict(df.loc[te, cols[v]].values)
for v in VIEWS:
    df[f"pred|{v}"] = pred[v]
df.to_csv(out / "pilot_predictions.csv", index=False)


def mf1(y, p):
    labs = sorted(set(y))
    return f1_score(y, p, labels=labs, average="macro", zero_division=0)


def benign_fpr(d, v):
    b = d[d.label == 0]
    return float((b[f"pred|{v}"] != 0).mean()) if len(b) else np.nan


def per_seed(d, fn):
    return [fn(x) for _, x in d.groupby("seed")]


def ms(vals):
    vals = [x for x in vals if not np.isnan(x)]
    return f"{np.mean(vals):.3f} ± {np.std(vals):.3f}"


rows = []
for alpha in sorted(df.alpha.unique()):
    da = df[df.alpha == alpha]
    segs = {"static (all rounds)": da[da.schedule == "static"],
            "switch: before (r<=10)": da[(da.schedule == "switch") & (da["round"] <= half)],
            "switch: just after (r11-15)": da[(da.schedule == "switch") & (da["round"].between(half + 1, half + 5))],
            "switch: later (r16-20)": da[(da.schedule == "switch") & (da["round"] > half + 5)]}
    for seg, d in segs.items():
        for v in VIEWS:
            rows.append(dict(alpha=alpha, segment=seg, design=v,
                             macro_f1=ms(per_seed(d, lambda x: mf1(x.label.values, x[f"pred|{v}"].values))),
                             benign_fpr=ms(per_seed(d, lambda x: benign_fpr(x, v))),
                             _f1=np.mean(per_seed(d, lambda x: mf1(x.label.values, x[f"pred|{v}"].values)))))
R = pd.DataFrame(rows)
R.drop(columns="_f1").to_csv(out / "pilot_table.csv", index=False)

# detection delay after the switch (attackers in switch runs): rounds until correct new type twice in a row
drows = []
for alpha in sorted(df.alpha.unique()):
    d = df[(df.alpha == alpha) & (df.schedule == "switch") & (df.label != 0)]
    for v in VIEWS:
        delays, never = [], 0
        for (s, c), x in d.groupby(["seed", "client"]):
            x = x.sort_values("round")
            new = x[x["round"] == a.rounds].label.iloc[0]
            post = x[x["round"] > half]
            ok = (post[f"pred|{v}"].values == new)
            hit = next((i for i in range(len(ok) - 1) if ok[i] and ok[i + 1]), None)
            if hit is None:
                never += 1
            else:
                delays.append(hit)
        n = len(delays) + never
        drows.append(dict(alpha=alpha, design=v, attackers=n, never_recovered=f"{never}/{n}",
                          median_delay_rounds=(float(np.median(delays)) if delays else np.nan)))
D = pd.DataFrame(drows)
D.to_csv(out / "pilot_delay.csv", index=False)

# how often does a label-flip attacker actually flip anything? (ground-truth validity)
lf = df[df.label == 3]
L = lf.groupby(["alpha", "schedule"]).agg(lf_client_rounds=("label", "size"),
                                          zero_effect=("lf_flipped", lambda s: float((s == 0).mean())),
                                          mean_flipped=("lf_flipped", "mean")).reset_index()
L.to_csv(out / "pilot_labelflip_effect.csv", index=False)

# figure: macro-F1 per round in switch runs
fig, ax = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
for k, alpha in enumerate(sorted(df.alpha.unique())):
    d = df[(df.alpha == alpha) & (df.schedule == "switch")]
    for v in VIEWS:
        ys = [mf1(x.label.values, x[f"pred|{v}"].values) for _, x in d.groupby("round")]
        ax[k].plot(sorted(d["round"].unique()), ys, marker="o", ms=3, label=v)
    ax[k].axvline(half + 0.5, color="k", ls=":", lw=1)
    ax[k].set_title(f"Dirichlet alpha = {alpha:g} (switch after round {half})", fontsize=9)
    ax[k].set_xlabel("round"); ax[k].grid(alpha=.3)
ax[0].set_ylabel("macro-F1 (pooled over held-out seeds)"); ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(out / "pilot_switch_f1.png", dpi=200)

# global accuracy under attack (last round)
acc = df.drop_duplicates(["alpha", "schedule", "seed", "round"]).query("round == @a.rounds") \
    .groupby(["alpha", "schedule"]).global_acc.agg(["mean", "std"]).round(3)
acc.to_csv(out / "pilot_global_acc.csv")

md = ["# Pilot results (leave-one-seed-out, %d seeds)\n" % len(seeds)]
for name, tbl in (("Macro-F1 and benign FPR by design", R.drop(columns="_f1")), ("Detection delay after switch", D),
                  ("Label-flip effectiveness", L.round(3)), ("Global accuracy at last round (no defence)", acc.reset_index())):
    md += [f"## {name}", tbl.to_markdown(index=False), ""]
(out / "pilot_results.md").write_text("\n".join(md))
print("\n".join(md))
