"""Shared helpers for the morning analyses (reads data/logs/<dataset folder>, writes to OUT_DIR)."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))  # src/ on the import path
import glob
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

from fl.features import FEATURES

ROOT = Path(__file__).resolve().parents[3]
RUNS = ROOT / os.environ.get("RUNS_DIR", "data/logs")
OUT = ROOT / os.environ.get("OUT_DIR", "results/analysis")
OUT.mkdir(parents=True, exist_ok=True)
EMA = [f"ema_{f}" for f in FEATURES]
COLS = FEATURES + EMA
TYPES = {1: "sign", 2: "noise", 3: "labelflip", 4: "stealth"}
JOBS = int(os.environ.get("RF_JOBS", "2"))


def load(dirname):
    files = sorted(glob.glob(str(RUNS / dirname / "*.csv")))
    if not files:
        return None
    dfs = []
    for f in files:
        try:
            d = pd.read_csv(f)
        except Exception:
            continue
        d["file"] = Path(f).stem
        dfs.append(d)
    if not dfs:
        return None
    df = pd.concat(dfs, ignore_index=True)
    if "frac" not in df:
        df["frac"] = 0.3
    if "dataset" not in df:
        df["dataset"] = "mnist"
    df = df.sort_values(["file", "client", "round"]).reset_index(drop=True)
    g = df.groupby(["file", "client"])
    for f in FEATURES:
        df[f"ema_{f}"] = g[f].transform(lambda s: s.ewm(alpha=0.3, adjust=False).mean())
    return df


def fit(df):
    return RandomForestClassifier(n_estimators=150, min_samples_leaf=3, class_weight="balanced", random_state=0, n_jobs=JOBS).fit(
        df[COLS].values, df.label.values)


def evaluate(rf, te):
    p = rf.predict(te[COLS].values)
    y = te.label.values
    b, m = y == 0, y > 0
    out = dict(macro_f1=f1_score(y, p, labels=sorted(set(y.tolist())), average="macro", zero_division=0),
               benign_fpr=float((p[b] > 0).mean()) if b.any() else np.nan,
               attack_recall=float((p[m] > 0).mean()) if m.any() else np.nan)
    for k, n in TYPES.items():
        out[f"recall_{n}"] = float((p[y == k] > 0).mean()) if (y == k).any() else np.nan
    return out


def ms(x):
    x = np.asarray(list(x), float)
    return "n/a" if np.all(np.isnan(x)) else f"{np.nanmean(x):.3f} ± {np.nanstd(x):.3f}"


def write(name, lines):
    (OUT / name).write_text("\n".join(lines))
    print("\n".join(lines))


def no_data(name, what):
    write(name, [f"# {name}", "", f"No data yet for: {what}."])
