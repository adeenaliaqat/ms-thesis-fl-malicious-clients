"""Final analysis of experiment 2 incl. the soft-binary control: python closed_loop_pilot2_final.py"""
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[3]
A = pd.DataFrame([json.load(open(f)) for f in sorted(glob.glob(str(root / "data/logs/closed2/*.json")))])
B = pd.DataFrame([json.load(open(f)) for f in sorted(glob.glob(str(root / "data/logs/closed2b/*.json")))])
A["benign_excl_or_down_rate"] = np.where(A.condition == "binary", A.benign_excl_rate, np.where(A.condition == "oracle", 0.0, np.nan))
df = pd.concat([A[~A.condition.isin(["classaware"])], B], ignore_index=True)   # classaware from the re-run (has honest down-weight rate)
order = ["clean", "none", "median", "binary", "binary_soft", "classaware", "oracle"]


def ms(x):
    x = np.asarray(x, float)
    return f"{np.nanmean(x):.3f} ± {np.nanstd(x):.3f}"


def rec(r, cls):
    return float(np.array(r)[-5:][:, cls].mean())


md = ["# Experiment 2 final (4 seeds per cell; 30% attackers incl. colluding stealth pair; label flip on held class; switch after round 10)", ""]
for alpha in sorted(df.alpha.unique()):
    d = df[df.alpha == alpha]
    att = {r.seed: sorted(int(k) for k, v in r.flip_sources.items() if v >= 50) for _, r in d[d.condition == "none"].iterrows()}
    cl = {r.seed: r.recall for _, r in d[d.condition == "clean"].iterrows()}
    rows = []
    for c in order:
        x = d[d.condition == c]
        if x.empty:
            continue
        harm = [rec(cl[r.seed], att[r.seed]) - rec(r.recall, att[r.seed]) for _, r in x.iterrows() if att.get(r.seed) and r.seed in cl]
        rows.append(dict(condition=c, n=len(x), accuracy_last5=ms(x.mean_last5), targeted_harm=(ms(harm) if c != "clean" else "-"),
                         honest_excluded=(ms(x.benign_excl_rate) if c in ("binary", "binary_soft", "classaware", "oracle") else "-"),
                         honest_excl_or_downweighted=(ms(x.benign_excl_or_down_rate) if c in ("binary", "binary_soft", "classaware", "oracle") else "-"),
                         attackers_caught=(ms(x.attacker_downweight_or_excl_rate) if c in ("binary", "binary_soft", "classaware", "oracle") else "-")))
    md += [f"## alpha = {alpha:g}", pd.DataFrame(rows).to_markdown(index=False), ""]
    g = lambda c: d[d.condition == c].set_index("seed")
    clean, none, orc = d[d.condition == "clean"].mean_last5.mean(), d[d.condition == "none"].mean_last5.mean(), d[d.condition == "oracle"].mean_last5.mean()
    md.append(f"Attack harm (clean-none) {clean-none:.3f}; oracle gain over none {orc-none:.3f}; oracle gap to clean {clean-orc:.3f}.")
    for a_, b_ in (("classaware", "binary"), ("classaware", "binary_soft"), ("binary_soft", "binary")):
        s = sorted(set(g(a_).index) & set(g(b_).index))
        if s:
            diff = [g(a_).loc[k, "mean_last5"] - g(b_).loc[k, "mean_last5"] for k in s]
            md.append(f"Paired accuracy {a_} minus {b_} per seed: {[round(float(v), 3) for v in diff]} mean {np.mean(diff):+.3f}")
    for c in ("binary_soft", "classaware"):
        agg = {}
        for _, r in d[d.condition == c].iterrows():
            for t, (n, dn) in r.by_type.items():
                z = agg.setdefault(t, [0, 0]); z[0] += n; z[1] += dn
        names = {"1": "sign", "2": "noise", "3": "labelflip", "4": "stealth"}
        md.append(f"{c} attacker rounds caught by true type: " + ", ".join(f"{names[t]} {v[1]/max(v[0],1):.2f}" for t, v in sorted(agg.items())))
    md.append("")
(root / "results/pilots/closed2_final.md").write_text("\n".join(md))
print("\n".join(md))
