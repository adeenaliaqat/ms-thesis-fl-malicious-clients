"""Tests 6-9 (offline, on data/logs/logs2): persistence rule, threshold stability, significance, heterogeneity sweep.

Folds: leave-one-seed-out; for test seed s the next two seeds (cyclic) are calibration seeds, the rest train a random forest.
A client-round is ACCUSED when the predicted class is an attack with probability >= tau and (persistence k) the same attack class
was predicted with probability >= tau in each of the last k rounds.  Thresholds tau are chosen on calibration runs, per alpha,
as the smallest tau whose benign false-accusation rate is <= target under the same persistence rule.
python persistence_threshold_tests.py
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import glob
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from fl.features import FEATURES

root = Path(__file__).resolve().parents[3]
TAG = os.environ.get("OUT_TAG", "")
OUTD = root / os.environ.get("OUT_DIR", "results/offline")
OUTD.mkdir(parents=True, exist_ok=True)
RFJ = int(os.environ.get("RF_JOBS", "6"))
R_ = 20
df = pd.concat([pd.read_csv(f).assign(file=Path(f).stem) for d_ in os.environ.get("LOG_DIRS", "data/logs/logs2").split(",")
                for f in sorted(glob.glob(str(root / d_ / "*.csv")))], ignore_index=True)
keys = ["alpha", "schedule", "seed", "client"] + (["frac"] if "frac" in df.columns else [])
if "frac" in df.columns:
    df = df[df.frac == float(os.environ.get("FRAC", "0.3"))].reset_index(drop=True)
    keys = ["alpha", "schedule", "seed", "client"]
df = df.sort_values(keys + ["round"]).reset_index(drop=True)
assert (df.groupby(keys).size() == R_).all()
g = df.groupby(keys)
EMA = [f"ema_{f}" for f in FEATURES]
for f in FEATURES:
    df[f"ema_{f}"] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
G = df.iloc[::R_][keys].reset_index(drop=True)
Y = df.label.values.reshape(-1, R_)
SEEDS = sorted(df.seed.unique())
ALPHAS = sorted(df.alpha.unique())
GRID = np.round(np.linspace(0, 1, 101), 2)
DESIGNS = {"single-round": FEATURES, "decayed": EMA, "single+decayed": FEATURES + EMA}
COLS = DESIGNS["single+decayed"]


def persist(arr, k):
    ok = arr > 0
    for j in range(1, k):
        sh = np.zeros_like(arr)
        sh[:, j:] = arr[:, :-j]
        ok &= (sh == arr)
    return np.where(ok, arr, 0)


def final_labels(pred, pmax, tau, k):
    return persist(np.where((pred > 0) & (pmax >= tau), pred, 0), k)


def fpr_rec(fin, y):
    b, m = y == 0, y > 0
    return (float((fin[b] > 0).mean()) if b.any() else np.nan), (float((fin[m] > 0).mean()) if m.any() else np.nan)


def pick_tau(pred, pmax, y, k, target):
    for t in GRID:
        if fpr_rec(final_labels(pred, pmax, t, k), y)[0] <= target:
            return float(t)
    return 1.0


def delays(fin, y, sched):
    out = []
    idx = np.where((sched == "switch") & (y[:, 0] > 0) & (y[:, 0] != y[:, -1]))[0]
    for i in idx:
        new = y[i, -1]
        hit = np.where(fin[i, 10:] == new)[0]
        out.append(float(hit[0] + 1) if len(hit) else np.nan)
    return out


def fit(mask, cols):
    rf = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=RFJ)
    return rf.fit(df.loc[mask, cols].values, df.label.values[mask])


def group_mats(rf, cols, gmask):
    rows = np.repeat(gmask, R_)
    P = rf.predict_proba(df.loc[rows, cols].values)
    cl = rf.classes_
    pred = cl[P.argmax(1)].reshape(-1, R_)
    pmax = P.max(1).reshape(-1, R_)
    return pred, pmax


rows = []
base_rows = []
for i, s in enumerate(SEEDS):
    cal = [SEEDS[(i + 1) % len(SEEDS)], SEEDS[(i + 2) % len(SEEDS)]]
    tr_mask = (~df.seed.isin([s] + cal)).values
    rf = fit(tr_mask, COLS)
    gm_te = (G.seed == s).values
    gm_ca = G.seed.isin(cal).values
    pred_te, pmax_te = group_mats(rf, COLS, gm_te)
    pred_ca, pmax_ca = group_mats(rf, COLS, gm_ca)
    Gte, Gca = G[gm_te].reset_index(drop=True), G[gm_ca].reset_index(drop=True)
    Yte, Yca = Y[gm_te], Y[gm_ca]
    for alpha in ALPHAS:
        ta, ca_ = (Gte.alpha == alpha).values, (Gca.alpha == alpha).values
        if not ta.any() or not ca_.any():
            continue
        # no-abstention baseline
        fin0 = final_labels(pred_te[ta], pmax_te[ta], 0.0, 1)
        f0, r0 = fpr_rec(fin0, Yte[ta])
        base_rows.append(dict(alpha=alpha, seed=s, benign_fpr=f0, attack_recall=r0,
                              macro_f1=f1_score(Yte[ta].ravel(), fin0.ravel(), labels=[0, 1, 2, 3, 4], average="macro", zero_division=0),
                              **{f"recall_{n}": float((fin0[Yte[ta] == lab] > 0).mean()) for lab, n in ((1, "sign"), (2, "noise"), (3, "labelflip"), (4, "stealth"))}))
        first_cal_seed = cal[0]
        c1 = ca_ & (Gca.seed == first_cal_seed).values
        for variant, cmask, tscale in (("cal1", c1, 1.0), ("cal2", ca_, 1.0), ("cal2_cons", ca_, 0.6)):
            if not cmask.any():
                continue
            for target in (0.02, 0.05):
                for k in (1, 2, 3):
                    tau = pick_tau(pred_ca[cmask], pmax_ca[cmask], Yca[cmask], k, target * tscale)
                    fin = final_labels(pred_te[ta], pmax_te[ta], tau, k)
                    fp, rc = fpr_rec(fin, Yte[ta])
                    d = delays(fin, Yte[ta], Gte.schedule.values[ta])
                    y_ = Yte[ta]
                    rows.append(dict(alpha=alpha, seed=s, variant=variant, target=target, k=k, tau=tau, benign_fpr=fp, attack_recall=rc,
                                     named_correctly=float((fin == y_)[y_ > 0].mean()),
                                     labelflip_recall=float((fin[y_ == 3] > 0).mean()),
                                     macro_f1=f1_score(y_.ravel(), fin.ravel(), labels=[0, 1, 2, 3, 4], average="macro", zero_division=0),
                                     delay_median=(float(np.nanmedian(d)) if d and not np.all(np.isnan(d)) else np.nan),
                                     never=(float(np.mean(np.isnan(d))) if d else np.nan)))
Rr = pd.DataFrame(rows)
Br = pd.DataFrame(base_rows)
Rr.to_csv(OUTD / f"tests5to8{TAG}_folds.csv", index=False)
Br.to_csv(OUTD / f"tests5to8{TAG}_baseline_folds.csv", index=False)


def ms(x):
    x = np.asarray(x, float)
    return f"{np.nanmean(x):.3f} ± {np.nanstd(x):.3f}"


md = ["# Tests 6-9 (offline): persistence, threshold stability, significance, heterogeneity sweep",
      f"Seeds in logs: {len(SEEDS)}; alphas: {ALPHAS}. Folds: leave-one-seed-out with two calibration seeds.", ""]

# --- Test 9 heterogeneity sweep (no abstention)
sw = Br.groupby("alpha").agg(seeds=("seed", "nunique"), benign_fpr=("benign_fpr", ms), attack_recall=("attack_recall", ms),
                             macro_f1=("macro_f1", ms), labelflip_recall=("recall_labelflip", ms), sign_recall=("recall_sign", ms),
                             noise_recall=("recall_noise", ms), stealth_recall=("recall_stealth", ms)).reset_index().sort_values("alpha", ascending=False)
md += ["## Test 9: heterogeneity sweep (no abstention, single+decayed features)", sw.to_markdown(index=False), ""]

# --- Test 6 persistence at equal false-accusation target
for alpha in ALPHAS:
    sub = Rr[(Rr.alpha == alpha) & (Rr.variant == "cal2") & (Rr.target == 0.05)]
    if sub.empty:
        continue
    t = sub.groupby("k").agg(folds=("seed", "nunique"), tau=("tau", "mean"), benign_fpr=("benign_fpr", ms), within_target=("benign_fpr", lambda x: f"{(np.asarray(x) <= 0.05).mean():.2f}"),
                              attack_recall=("attack_recall", ms), labelflip_recall=("labelflip_recall", ms), macro_f1=("macro_f1", ms),
                              median_delay_rounds=("delay_median", lambda x: f"{np.nanmedian(x):.1f}" if np.isfinite(np.asarray(x, float)).any() else "nan"),
                              never_recovered=("never", lambda x: f"{np.nanmean(x):.2f}")).reset_index()
    md += [f"## Test 6: persistence k at 5% target, alpha = {alpha:g} (two calibration seeds)", t.to_markdown(index=False), ""]

# --- Test 7 threshold stability
for alpha in ALPHAS:
    sub = Rr[(Rr.alpha == alpha) & (Rr.k == 1)]
    if sub.empty or alpha in (100.0, 1.0):
        continue
    rows7 = []
    for target in (0.02, 0.05):
        for v in ("cal1", "cal2", "cal2_cons"):
            x = sub[(sub.target == target) & (sub.variant == v)]
            if x.empty:
                continue
            rows7.append(dict(target=target, threshold_choice=v, folds=len(x), achieved_fpr=ms(x.benign_fpr),
                              within_target=f"{(x.benign_fpr <= target).mean():.2f}", mean_overshoot=f"{(x.benign_fpr - target).mean():+.3f}",
                              attack_recall=ms(x.attack_recall)))
    md += [f"## Test 7: threshold stability, alpha = {alpha:g}, k = 1", pd.DataFrame(rows7).to_markdown(index=False), ""]

# --- Test 8 significance
sig = []
for alpha in (0.1, 0.5, 0.05):
    sub = Rr[(Rr.alpha == alpha) & (Rr.variant == "cal2") & (Rr.target == 0.05)]
    for k in (2, 3):
        a_ = sub[sub.k == 1].set_index("seed"); b_ = sub[sub.k == k].set_index("seed")
        common = sorted(set(a_.index) & set(b_.index))
        if len(common) < 5:
            continue
        for metric in ("attack_recall", "benign_fpr", "labelflip_recall"):
            d_ = np.array([b_.loc[c, metric] - a_.loc[c, metric] for c in common])
            try:
                p = wilcoxon(d_).pvalue if np.any(d_ != 0) else 1.0
            except ValueError:
                p = 1.0
            sig.append(dict(alpha=alpha, comparison=f"k={k} minus k=1", metric=metric, n_seeds=len(common), mean_diff=round(float(d_.mean()), 3),
                            wins=int((d_ > 0).sum()), p_wilcoxon=round(float(p), 4)))
des = []
for i, s in enumerate(SEEDS):
    cal = [SEEDS[(i + 1) % len(SEEDS)], SEEDS[(i + 2) % len(SEEDS)]]
    tr_mask = (~df.seed.isin([s] + cal)).values
    for dn, cols in DESIGNS.items():
        rf = fit(tr_mask, cols)
        gm = (G.seed == s).values
        pr, pm = group_mats(rf, cols, gm)
        Gs = G[gm].reset_index(drop=True); Ys = Y[gm]
        for alpha in (0.1, 0.5, 0.05):
            m_ = (Gs.alpha == alpha).values
            if not m_.any():
                continue
            fin = final_labels(pr[m_], pm[m_], 0.0, 1)
            f_, r_ = fpr_rec(fin, Ys[m_])
            des.append(dict(alpha=alpha, seed=s, design=dn, benign_fpr=f_, attack_recall=r_,
                            macro_f1=f1_score(Ys[m_].ravel(), fin.ravel(), labels=[0, 1, 2, 3, 4], average="macro", zero_division=0)))
D = pd.DataFrame(des)
for alpha in (0.1, 0.5, 0.05):
    sub = D[D.alpha == alpha]
    for a_name, b_name in (("single-round", "decayed"), ("single-round", "single+decayed"), ("decayed", "single+decayed")):
        x = sub[sub.design == a_name].set_index("seed"); y = sub[sub.design == b_name].set_index("seed")
        common = sorted(set(x.index) & set(y.index))
        if len(common) < 5:
            continue
        for metric in ("macro_f1", "benign_fpr"):
            d_ = np.array([y.loc[c, metric] - x.loc[c, metric] for c in common])
            p = wilcoxon(d_).pvalue if np.any(d_ != 0) else 1.0
            sig.append(dict(alpha=alpha, comparison=f"{b_name} minus {a_name}", metric=metric, n_seeds=len(common), mean_diff=round(float(d_.mean()), 3),
                            wins=int((d_ > 0).sum()), p_wilcoxon=round(float(p), 4)))
S = pd.DataFrame(sig)
md += ["## Test 8: paired Wilcoxon signed-rank tests over seeds (uncorrected p; many comparisons)", S.to_markdown(index=False), "",
       "Note: with 6 paired seeds the smallest possible two-sided exact p is 0.031; with 10 seeds it is 0.002."]
(OUTD / f"tests5to8{TAG}_results.md").write_text("\n".join(md))
print("\n".join(md))

fig, ax = plt.subplots(1, 3, figsize=(10, 3))
sw2 = Br.groupby("alpha").agg(fpr=("benign_fpr", "mean"), fpr_sd=("benign_fpr", "std"), lf=("recall_labelflip", "mean"), lf_sd=("recall_labelflip", "std"),
                              f1=("macro_f1", "mean"), f1_sd=("macro_f1", "std")).reset_index().sort_values("alpha")
for a, (c, sd, t) in zip(ax, (("fpr", "fpr_sd", "benign false-accusation rate"), ("lf", "lf_sd", "label-flip recall"), ("f1", "f1_sd", "macro-F1"))):
    a.errorbar(sw2.alpha, sw2[c], yerr=sw2[sd].fillna(0), marker="o", capsize=2)
    a.set_xscale("log"); a.set_xlabel("Dirichlet alpha (log; right = more IID)"); a.set_title(t, fontsize=9); a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(OUTD / f"tests5to8{TAG}_sweep.png", dpi=200)
