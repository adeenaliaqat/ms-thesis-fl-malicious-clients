"""Sweeps: attack strength, samples per client, federation size.
A detector trained on the standard grid setting (strength x1, 600 samples, 20 clients) is tested under each changed condition."""
import re

import pandas as pd

import study_common as C

M = C.load("logs_grid")
md = ["# Sweeps (detector trained on the standard MNIST grid, leave-one-seed-out)", ""]
if M is None:
    C.no_data("sweeps_results.md", "data/logs/logs_grid (needed as the baseline detector)")
    raise SystemExit(0)
base = M[(M.frac == 0.3) & (M.schedule == "switch")]


def sweep(dirname, regex, name, base_value):
    T = C.load(dirname)
    if T is None:
        return [f"## {name}", "No data yet.", ""]
    T["param"] = T.file.str.extract(regex, expand=False).astype(float)
    rows = []
    for s in sorted(T.seed.unique()):
        train = M[M.seed != s]
        if len(train) == 0:
            continue
        rf = C.fit(train)
        for (a, p), g in T[T.seed == s].groupby(["alpha", "param"]):
            rows.append(dict(alpha=a, param=p, seed=s, **C.evaluate(rf, g)))
        for a, g in base[base.seed == s].groupby("alpha"):
            rows.append(dict(alpha=a, param=base_value, seed=s, **C.evaluate(rf, g)))
    R = pd.DataFrame(rows)
    out = [f"## {name} ({T.file.nunique()} runs; baseline value {base_value} from the grid)"]
    for metric in ("macro_f1", "benign_fpr", "recall_sign", "recall_noise", "recall_labelflip", "recall_stealth"):
        t = R.pivot_table(index="param", columns="alpha", values=metric, aggfunc=C.ms).sort_index()
        out += [f"### {metric} (rows: {name}, columns: alpha)", t.to_markdown(), ""]
    R.to_csv(C.OUT / f"sweep_{dirname}.csv", index=False)
    return out


md += sweep("logs_strength", r"_x([0-9.]+)$", "attack strength multiplier", 1.0)
md += sweep("logs_samples", r"_n(\d+)$", "samples per client", 600.0)
md += sweep("logs_fedsize", r"_c(\d+)$", "number of clients", 20.0)
C.write("sweeps_results.md", md)
