"""RQ3 pilot: calibrated abstention. Offline, on data/logs/logs2 (16 open-loop runs, 4 seeds x 2 alphas x 2 schedules).

For each held-out test seed s: train on two seeds, choose the abstention threshold tau on a third (calibration) seed so that the
benign false-accusation rate is <= target, evaluate on seed s. A client is accused of an attack iff the predicted class is an
attack and its probability >= tau; otherwise it is treated as not accused.
python abstention.py
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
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

root = Path(__file__).resolve().parents[3]
df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / "data/logs/logs2/*.csv")))], ignore_index=True)
df = df.sort_values(["alpha", "schedule", "seed", "client", "round"]).reset_index(drop=True)
g = df.groupby(["alpha", "schedule", "seed", "client"])
EMA = [f"ema_{f}" for f in FEATURES]
for f in FEATURES:
    df[f"ema_{f}"] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
DESIGNS = {"single-round": FEATURES, "decayed": EMA, "single+decayed": FEATURES + EMA}
SEEDS = sorted(df.seed.unique())
GRID = np.round(np.linspace(0, 1, 101), 2)
TARGETS = [0.02, 0.05, 0.10]
NAMES = {0: "benign", 1: "sign", 2: "noise", 3: "labelflip", 4: "stealth"}


def fit(rows, cols):
    rf = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=6)
    return rf.fit(rows[cols].values, rows.label.values)


def decide(P, classes, tau):
    pred = classes[P.argmax(1)]
    pmax = P.max(1)
    flagged = (pred != 0) & (pmax >= tau)
    return np.where(flagged, pred, 0), flagged, pmax, pred


def rates(y, P, classes, tau):
    final, flagged, _, _ = decide(P, classes, tau)
    b, m = y == 0, y != 0
    return float(flagged[b].mean()) if b.any() else np.nan, float(flagged[m].mean()) if m.any() else np.nan, final


def pick_tau(y, P, classes, target):
    for t in GRID:
        fpr, _, _ = rates(y, P, classes, t)
        if fpr <= target:
            return t
    return 1.0


rows, curves = [], {}
for dname, cols in DESIGNS.items():
    for k, test_seed in enumerate(SEEDS):
        cal_seed = SEEDS[(k + 1) % len(SEEDS)]
        tr = df[~df.seed.isin([test_seed, cal_seed])]
        ca, te = df[df.seed == cal_seed], df[df.seed == test_seed]
        rf = fit(tr, cols)
        cl = rf.classes_
        Pca, Pte = rf.predict_proba(ca[cols].values), rf.predict_proba(te[cols].values)
        for alpha in sorted(df.alpha.unique()):
            ma, mt = (ca.alpha == alpha).values, (te.alpha == alpha).values
            yt = te.label.values[mt]
            f0, r0, fin0 = rates(yt, Pte[mt], cl, 0.0)
            rows.append(dict(design=dname, alpha=alpha, target="none (tau=0)", fold=test_seed, tau=0.0, benign_fpr=f0, attack_recall=r0,
                             macro_f1=f1_score(yt, fin0, labels=[0, 1, 2, 3, 4], average="macro", zero_division=0)))
            for T in TARGETS:
                tau = pick_tau(ca.label.values[ma], Pca[ma], cl, T)
                f1_, r1, fin = rates(yt, Pte[mt], cl, tau)
                rows.append(dict(design=dname, alpha=alpha, target=f"{int(T*100)}%", fold=test_seed, tau=tau, benign_fpr=f1_, attack_recall=r1,
                                 macro_f1=f1_score(yt, fin, labels=[0, 1, 2, 3, 4], average="macro", zero_division=0)))
            for t in GRID:
                fpr, rec_, _ = rates(yt, Pte[mt], cl, t)
                curves.setdefault((dname, alpha), []).append((t, fpr, rec_))
R = pd.DataFrame(rows)
R.to_csv(root / "results/offline/abstention_folds.csv", index=False)


def ms(x):
    return f"{np.nanmean(x):.3f} ± {np.nanstd(x):.3f}"


md = ["# Calibrated abstention pilot (RQ3), offline on 16 open-loop logs, 4 folds (train 2 seeds, calibrate 1, test 1)", ""]
order = ["none (tau=0)", "2%", "5%", "10%"]
for alpha in sorted(R.alpha.unique()):
    sub = R[R.alpha == alpha]
    t = (sub.groupby(["design", "target"]).agg(tau=("tau", "mean"), benign_fpr=("benign_fpr", ms), attack_recall=("attack_recall", ms),
                                                 macro_f1=("macro_f1", ms)).reset_index())
    t["target"] = pd.Categorical(t["target"], order)
    md += [f"## alpha = {alpha:g}", t.sort_values(["design", "target"]).round(3).to_markdown(index=False), ""]

# type-wise recall at 5% target (single+decayed)
tw = []
for k, test_seed in enumerate(SEEDS):
    cal_seed = SEEDS[(k + 1) % len(SEEDS)]
    cols = DESIGNS["single+decayed"]
    tr = df[~df.seed.isin([test_seed, cal_seed])]
    ca, te = df[df.seed == cal_seed], df[df.seed == test_seed]
    rf = fit(tr, cols); cl = rf.classes_
    Pca, Pte = rf.predict_proba(ca[cols].values), rf.predict_proba(te[cols].values)
    for alpha in sorted(df.alpha.unique()):
        ma, mt = (ca.alpha == alpha).values, (te.alpha == alpha).values
        tau = pick_tau(ca.label.values[ma], Pca[ma], cl, 0.05)
        yt = te.label.values[mt]
        _, flagged, _, pred = decide(Pte[mt], cl, tau)
        for lab in (1, 2, 3, 4):
            s = yt == lab
            if s.any():
                tw.append(dict(alpha=alpha, type=NAMES[lab], n=int(s.sum()), caught=float(flagged[s].mean()), named_correctly=float((flagged & (pred == lab))[s].mean())))
TW = pd.DataFrame(tw).groupby(["alpha", "type"]).agg(n=("n", "sum"), caught=("caught", "mean"), named_correctly=("named_correctly", "mean")).round(3).reset_index()
md += ["## Per attack type at the 5% target (single+decayed)", TW.to_markdown(index=False), ""]

# open set
osr = []
cols = DESIGNS["single+decayed"]
for hold in (1, 2, 3, 4):
    for k, test_seed in enumerate(SEEDS):
        cal_seed = SEEDS[(k + 1) % len(SEEDS)]
        tr = df[~df.seed.isin([test_seed, cal_seed]) & (df.label != hold)]
        ca, te = df[df.seed == cal_seed], df[df.seed == test_seed]
        rf = fit(tr, cols); cl = rf.classes_
        Pca, Pte = rf.predict_proba(ca[cols].values), rf.predict_proba(te[cols].values)
        for alpha in sorted(df.alpha.unique()):
            ma, mt = (ca.alpha == alpha).values, (te.alpha == alpha).values
            tau = pick_tau(ca.label.values[ma], Pca[ma], cl, 0.05)
            yt = te.label.values[mt]
            s = yt == hold
            if not s.any():
                continue
            P = Pte[mt][s]
            pred = cl[P.argmax(1)]; pmax = P.max(1)
            osr.append(dict(alpha=alpha, withheld=NAMES[hold], n=int(s.sum()),
                            accused_as_known_attack=float(((pred != 0) & (pmax >= tau)).mean()),
                            routed_to_unknown=float((pmax < tau).mean()),
                            silently_benign=float(((pred == 0) & (pmax >= tau)).mean())))
O = pd.DataFrame(osr).groupby(["alpha", "withheld"]).agg(n=("n", "sum"), accused_as_known_attack=("accused_as_known_attack", "mean"),
                                                        routed_to_unknown=("routed_to_unknown", "mean"),
                                                        silently_benign=("silently_benign", "mean")).round(3).reset_index()
md += ["## Open set: one attack type withheld from training (5% target, single+decayed)", O.to_markdown(index=False), ""]
(root / "results/offline/abstention_results.md").write_text("\n".join(md))
print("\n".join(md))

fig, ax = plt.subplots(1, 2, figsize=(9, 3.3), sharey=True)
for i, alpha in enumerate(sorted(df.alpha.unique())):
    for dname in ("single-round", "decayed", "single+decayed"):
        a = np.array(curves[(dname, alpha)])
        agg = pd.DataFrame(a, columns=["tau", "fpr", "rec"]).groupby("tau").mean().reset_index()
        ax[i].plot(agg.fpr, agg.rec, label=dname, lw=1.5)
    ax[i].set_title(f"alpha = {alpha:g}", fontsize=9); ax[i].set_xlabel("benign false-accusation rate"); ax[i].grid(alpha=.3)
    ax[i].set_xlim(0, 0.4)
ax[0].set_ylabel("attacker recall"); ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(root / "results/offline/abstention_curve.png", dpi=200)
