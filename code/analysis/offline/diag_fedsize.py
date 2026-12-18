"""Diagnose the 40-client type confusion: confusion matrices and feature shifts by federation size (detector trained at 20 clients)."""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "study"))  # code/ on the import path
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

from an_common import COLS, load
from fl.features import FEATURES
import joblib

ROOT = Path(__file__).resolve().parents[2]
rf = joblib.load(ROOT / "runs/cache/demo_model.joblib")
df = load("logs_fedsize")
print(df.columns.tolist()[:25])
print(df.groupby(["alpha"]).size())
nclients = df.groupby("file").client.max() + 1
df["n_clients"] = df.file.map(nclients)
df["pred"] = rf.predict(df[COLS].values)
names = ["benign", "sign", "noise", "labelflip", "stealth"]
out = []
for (n, a), g in df.groupby(["n_clients", "alpha"]):
    cm = confusion_matrix(g.label, g.pred, labels=range(5))
    out.append(f"## {n} clients, alpha {a} (rows true, cols predicted: {names})\n{cm}\n")
    print(out[-1])
print("feature means by federation size, benign vs attack types (alpha 100):")
t = df[df.alpha == 100].groupby(["n_clients", "label"])[FEATURES].mean().round(3)
print(t.to_string())
Path(ROOT / "runs/results/analysis_final_v2/fedsize_diagnosis.md").write_text("\n".join(out) + "\n" + t.to_string())
