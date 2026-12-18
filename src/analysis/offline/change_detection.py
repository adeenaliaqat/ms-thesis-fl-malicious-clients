"""Change-detection test on data/logs/logs2 (switch schedule): does an adaptive history that resets when a client's behaviour shifts
recover faster after an attack switch than single-round, short-window, cumulative or fixed-decay histories?

Adaptive design: per client, standardise features; CUSUM statistic s_t = max(0, s_{t-1} + mean|z_t - ema_{t-1}| - k);
if s_t > h the history is reset to the current features, otherwise ema_t = 0.7*ema_{t-1} + 0.3*z_t.  (k, h) are fixed values,
reported as a sensitivity grid; none is tuned on test data.
python change_detection.py
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from fl.features import FEATURES

root = Path(__file__).resolve().parents[3]
df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / "data/logs/logs2/*.csv")))], ignore_index=True)
keys = ["alpha", "schedule", "seed", "client"]
df = df.sort_values(keys + ["round"]).reset_index(drop=True)
R = 20
g = df.groupby(keys)
for f in FEATURES:
    df[f"single|{f}"] = df[f]
    df[f"short|{f}"] = g[f].transform(lambda s: s.rolling(3, min_periods=1).mean())
    df[f"cumulative|{f}"] = g[f].transform(lambda s: s.expanding().mean())
    df[f"decayed|{f}"] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
Z = ((df[FEATURES] - df[FEATURES].mean()) / df[FEATURES].std().replace(0, 1)).values.reshape(-1, R, len(FEATURES))
CFG = {"cusum k0.5 h2": (0.5, 2.0), "cusum k1.0 h3": (1.0, 3.0), "cusum k1.5 h4": (1.5, 4.0)}
for name, (k, h) in CFG.items():
    out = np.zeros_like(Z)
    resets = 0
    for i in range(Z.shape[0]):
        ema = Z[i, 0].copy(); s = 0.0; out[i, 0] = ema
        for t in range(1, R):
            s = max(0.0, s + float(np.abs(Z[i, t] - ema).mean()) - k)
            if s > h:
                ema, s = Z[i, t].copy(), 0.0
                resets += 1
            else:
                ema = 0.7 * ema + 0.3 * Z[i, t]
            out[i, t] = ema
    for j, f in enumerate(FEATURES):
        df[f"{name}|{f}"] = out[:, :, j].reshape(-1)
    print(name, "resets per client:", round(resets / Z.shape[0], 2), flush=True)
DESIGNS = ["single", "short", "cumulative", "decayed"] + list(CFG)
cols = {d: [f"{d}|{f}" for f in FEATURES] for d in DESIGNS}
ALPHAS = [0.1, 0.5, 100.0]
rows = []
for s in range(5):
    tr_all = df[(df.seed != s) & (df.alpha.isin(ALPHAS))]
    for d in DESIGNS:
        rf = RandomForestClassifier(n_estimators=150, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=2).fit(
            tr_all[cols[d]].values, tr_all.label.values)
        for alpha in ALPHAS:
            te = df[(df.seed == s) & (df.alpha == alpha) & (df.schedule == "switch")]
            if te.empty:
                continue
            p = rf.predict(te[cols[d]].values)
            te = te.assign(pred=p)
            post = te[te["round"].between(11, 15)]
            att = te[(te.label > 0)]
            delays, never = [], 0
            for _, x in att.groupby("client"):
                x = x.sort_values("round")
                if x.label.iloc[0] == x.label.iloc[-1]:
                    continue
                new = x.label.iloc[-1]
                ok = (x[x["round"] > 10].pred.values == new)
                hit = next((i for i in range(len(ok) - 1) if ok[i] and ok[i + 1]), None)
                delays.append(np.nan if hit is None else hit)
            b = te.label == 0
            rows.append(dict(design=d, alpha=alpha, seed=s,
                             post_switch_macro_f1=f1_score(post.label, post.pred, labels=[0, 1, 2, 3, 4], average="macro", zero_division=0),
                             overall_macro_f1=f1_score(te.label, te.pred, labels=[0, 1, 2, 3, 4], average="macro", zero_division=0),
                             benign_fpr=float((te.pred[b] > 0).mean()),
                             delay_median=float(np.nanmedian(delays)) if delays and not np.all(np.isnan(delays)) else np.nan,
                             never_recovered=float(np.mean(np.isnan(delays))) if delays else np.nan))
D = pd.DataFrame(rows)
D.to_csv(root / "results/offline/change_detection_folds.csv", index=False)


def ms(x):
    x = np.asarray(x, float)
    return f"{np.nanmean(x):.3f} ± {np.nanstd(x):.3f}"


md = ["# Change-detection test (offline, logs2, switch schedule, leave-one-seed-out, test seeds 0-4)", ""]
for alpha in ALPHAS:
    t = D[D.alpha == alpha].groupby("design").agg(post_switch_macro_f1=("post_switch_macro_f1", ms), overall_macro_f1=("overall_macro_f1", ms),
                                                   benign_fpr=("benign_fpr", ms), median_delay_rounds=("delay_median", ms),
                                                   never_recovered=("never_recovered", ms)).reindex(DESIGNS).reset_index()
    md += [f"## alpha = {alpha:g}", t.to_markdown(index=False), ""]
(root / "results/offline/change_detection_results.md").write_text("\n".join(md))
print("\n".join(md))
