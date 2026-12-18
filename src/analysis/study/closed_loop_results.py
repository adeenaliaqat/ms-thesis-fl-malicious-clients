"""Closed-loop mitigation at scale (data/logs/closed3): accuracy, targeted harm, honest clients affected, paired tests."""
import glob
import json

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

import study_common as C

files = sorted(glob.glob(str(C.RUNS / "closed3/*.json")))
if not files:
    C.no_data("closed_results.md", "data/logs/closed3")
    raise SystemExit(0)
A = pd.DataFrame([json.load(open(f)) for f in files])
if "benign_excl_or_down_rate" not in A:
    A["benign_excl_or_down_rate"] = np.nan
order = ["clean", "none", "median", "binary", "binary_soft", "classaware", "oracle"]


def rec(r, cls):
    return float(np.array(r)[-5:][:, cls].mean())


md = [f"# Closed-loop at scale ({len(A)} runs)", ""]
for alpha in sorted(A.alpha.unique()):
    d = A[A.alpha == alpha]
    att = {r.seed: sorted(int(k) for k, v in r.flip_sources.items() if v >= 50) for _, r in d[d.condition == "none"].iterrows()}
    cl = {r.seed: r.recall for _, r in d[d.condition == "clean"].iterrows()}
    rows = []
    for c in order:
        x = d[d.condition == c]
        if x.empty:
            continue
        harm = [rec(cl[r.seed], att[r.seed]) - rec(r.recall, att[r.seed]) for _, r in x.iterrows() if att.get(r.seed) and r.seed in cl]
        rows.append(dict(condition=c, n_seeds=len(x), accuracy_last5=C.ms(x.mean_last5), targeted_harm=(C.ms(harm) if c != "clean" else "-"),
                         honest_excluded_or_downweighted=(C.ms(x.benign_excl_or_down_rate) if c in ("binary", "binary_soft", "classaware", "oracle") else "-"),
                         attackers_caught=(C.ms(x.attacker_downweight_or_excl_rate) if c in ("binary", "binary_soft", "classaware", "oracle") else "-")))
    md += [f"## alpha = {alpha:g}", pd.DataFrame(rows).to_markdown(index=False), ""]
    g = lambda c: d[d.condition == c].set_index("seed")
    clean, none, orc = (d[d.condition == k].mean_last5.mean() for k in ("clean", "none", "oracle"))
    md.append(f"Attack harm (clean - none) {clean-none:.3f}; oracle gain over none {orc-none:.3f}; oracle gap to clean {clean-orc:.3f}.")
    for a_, b_ in (("classaware", "binary"), ("classaware", "binary_soft"), ("binary_soft", "binary"), ("binary", "none"), ("classaware", "none")):
        s = sorted(set(g(a_).index) & set(g(b_).index))
        if len(s) >= 5:
            diff = np.array([g(a_).loc[k, "mean_last5"] - g(b_).loc[k, "mean_last5"] for k in s])
            p = wilcoxon(diff).pvalue if np.any(diff != 0) else 1.0
            md.append(f"Paired accuracy {a_} minus {b_}: n={len(s)} seeds, mean {diff.mean():+.4f}, wins {(diff > 0).sum()}/{len(s)}, Wilcoxon p={p:.4f} (uncorrected)")
    md.append("")
C.write("closed_results.md", md)
