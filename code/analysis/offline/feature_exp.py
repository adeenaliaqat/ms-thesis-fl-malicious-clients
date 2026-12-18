"""Offline label-flip feature experiment: new features from saved raw updates, grouped CV by seed on the grid."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # code/ on the import path
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from scipy.stats import wilcoxon
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold

from fl.features import FEATURES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs" / "results" / "analysis_final_v2"
SL = {"c1": slice(0, 416), "c2": slice(416, 13248), "fcw": slice(13248, 18368)}
NEW = ["l_c1", "l_c2", "l_fcw", "knn3", "cos_mean", "hist_cos", "fcrow_min", "fcrow_std", "fcb_cos"]


def new_feats(U):
    """U: (R, N, P) float32. Returns (R, N, len(NEW))."""
    R, N, P = U.shape
    out = np.zeros((R, N, len(NEW)), np.float32)
    hist = None
    for r in range(R):
        D = torch.from_numpy(U[r])
        med = D.median(0).values
        cols = []
        for k, s in SL.items():
            cols.append(F.cosine_similarity(D[:, s], med[s].unsqueeze(0), dim=1))
        Dn = F.normalize(D, dim=1)
        S = Dn @ Dn.T
        S.fill_diagonal_(-2)
        cols.append(S.topk(3, dim=1).values.mean(1))
        mean = D.mean(0)
        cols.append(F.cosine_similarity(D, mean.unsqueeze(0), dim=1))
        cols.append(F.cosine_similarity(D, hist, dim=1) if hist is not None else torch.zeros(N))
        fc = D[:, 13248:18368].reshape(N, 10, 512)
        fcm = fc.median(0).values
        rc = F.cosine_similarity(fc, fcm.unsqueeze(0).expand_as(fc), dim=2)
        cols.append(rc.min(1).values)
        cols.append(rc.std(1))
        cols.append(F.cosine_similarity(D[:, 18368:], med[18368:].unsqueeze(0), dim=1))
        out[r] = torch.stack(cols, 1).numpy()
        hist = D if hist is None else 0.7 * hist + 0.3 * D
    return out


def build():
    rows = []
    for f in sorted(glob.glob(str(ROOT / "runs/logs/logs_grid/*.npz"))):
        c = pd.read_csv(f[:-4] + ".csv")
        U = np.load(f)["updates"].astype(np.float32)
        nf = new_feats(U)
        c = c.sort_values(["round", "client"]).reset_index(drop=True)
        r = c["round"].values - 1
        k = c["client"].values
        for j, n in enumerate(NEW):
            c[n] = nf[r, k, j]
        c["file"] = Path(f).stem
        rows.append(c)
    df = pd.concat(rows, ignore_index=True).sort_values(["file", "client", "round"]).reset_index(drop=True)
    g = df.groupby(["file", "client"])
    for f in FEATURES + NEW:
        df["ema_" + f] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
    return df


def main():
    cache = ROOT / "runs" / "cache" / "feature_exp_cache.pkl"
    df = pd.read_pickle(cache) if cache.exists() else build()
    if not cache.exists():
        df.to_pickle(cache)
    base = FEATURES + ["ema_" + f for f in FEATURES]
    sets = {"base": base,
            "base+layers": base + ["l_c1", "l_c2", "l_fcw", "ema_l_c1", "ema_l_c2", "ema_l_fcw"],
            "base+peers": base + ["knn3", "cos_mean", "ema_knn3", "ema_cos_mean"],
            "base+history": base + ["hist_cos", "ema_hist_cos"],
            "base+fcrows": base + ["fcrow_min", "fcrow_std", "fcb_cos", "ema_fcrow_min", "ema_fcrow_std", "ema_fcb_cos"],
            "base+all": base + NEW + ["ema_" + f for f in NEW]}
    seeds = df.seed.values
    res = []
    gkf = GroupKFold(n_splits=5)
    for name, cols in sets.items():
        for tr, te in gkf.split(df, groups=seeds):
            rf = RandomForestClassifier(n_estimators=150, min_samples_leaf=3, class_weight="balanced",
                                        random_state=0, n_jobs=6).fit(df.iloc[tr][cols].values, df.label.values[tr])
            t = df.iloc[te].copy()
            t["pred"] = rf.predict(t[cols].values)
            for (a, fr, sd), g in t.groupby(["alpha", "frac", "seed"]):
                y, p = g.label.values, g.pred.values
                res.append(dict(set=name, alpha=a, frac=fr, seed=sd,
                                macro_f1=f1_score(y, p, labels=sorted(set(y.tolist())), average="macro", zero_division=0),
                                fpr=(p[y == 0] > 0).mean(),
                                lf_recall=(p[y == 3] > 0).mean() if (y == 3).any() else np.nan,
                                lf_typed=(p[y == 3] == 3).mean() if (y == 3).any() else np.nan))
        print(name, "done", flush=True)
    R = pd.DataFrame(res)
    R.to_csv(OUT / "feature_exp_raw.csv", index=False)
    lines = ["# Label-flip feature experiment (grouped 5-fold CV by seed, MNIST grid, 15 seeds)", "",
             "| feature set | alpha | macro-F1 | benign FPR | label-flip recall | label-flip typed |", "|---|---|---|---|---|---|"]
    for name in sets:
        for a in sorted(R.alpha.unique()):
            g = R[(R.set == name) & (R.alpha == a)]
            lines.append(f"| {name} | {a} | {g.macro_f1.mean():.3f} | {g.fpr.mean():.3f} | {g.lf_recall.mean():.3f} | {g.lf_typed.mean():.3f} |")
    lines += ["", "## Paired tests vs base (per seed/frac/alpha means; Wilcoxon, Holm-corrected over all rows)", "",
              "| set | alpha | d macro-F1 | d lf_recall | p (lf_recall) | p (macro-F1) |", "|---|---|---|---|---|---|"]
    pv = []
    rows = []
    for name in list(sets)[1:]:
        for a in sorted(R.alpha.unique()):
            b = R[(R.set == "base") & (R.alpha == a)].groupby("seed")[["macro_f1", "lf_recall"]].mean()
            n = R[(R.set == name) & (R.alpha == a)].groupby("seed")[["macro_f1", "lf_recall"]].mean()
            d = n - b
            p1 = wilcoxon(d.lf_recall.dropna()).pvalue if d.lf_recall.abs().sum() > 0 else 1.0
            p2 = wilcoxon(d.macro_f1).pvalue if d.macro_f1.abs().sum() > 0 else 1.0
            rows.append((name, a, d.macro_f1.mean(), d.lf_recall.mean(), p1, p2))
            pv += [p1, p2]
    order = np.argsort(pv)
    adj = np.empty(len(pv))
    m = len(pv)
    run = 0
    for i, o in enumerate(order):
        run = max(run, (m - i) * pv[o])
        adj[o] = min(1, run)
    for i, (name, a, dm, dl, p1, p2) in enumerate(rows):
        lines.append(f"| {name} | {a} | {dm:+.4f} | {dl:+.4f} | {adj[2*i]:.4f} | {adj[2*i+1]:.4f} |")
    (OUT / "feature_exp.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
