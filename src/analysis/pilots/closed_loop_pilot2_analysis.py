"""Analyse closed-loop experiment 2: python closed_loop_pilot2_analysis.py"""
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[3]
R = [json.load(open(f)) for f in sorted(glob.glob(str(root / "data/logs/closed2/*.json")))]
df = pd.DataFrame(R)
order = ["clean", "none", "median", "binary", "classaware", "oracle"]
TYPES = {"1": "sign_flip", "2": "noise", "3": "label_flip", "4": "stealth"}


def ms(x):
    x = np.asarray(x, float)
    return f"{x.mean():.3f} ± {x.std():.3f}"


def last5_recall(rec, classes):
    r = np.array(rec)[-5:][:, classes]
    return float(r.mean())


md = ["# Closed-loop experiment 2 (30% attackers incl. stealth, label-flip on held class, switch after round 10)", ""]
for alpha in sorted(df.alpha.unique()):
    d = df[df.alpha == alpha]
    md.append(f"## Dirichlet alpha = {alpha:g}")
    rows = []
    # attacked classes per seed from the 'none' runs (flipping is independent of the defence)
    attacked = {}
    for _, r in d[d.condition == "none"].iterrows():
        attacked[r.seed] = sorted(int(k) for k, v in r.flip_sources.items() if v >= 50)
    clean_rec = {r.seed: r.recall for _, r in d[d.condition == "clean"].iterrows()}
    for c in order:
        x = d[d.condition == c]
        if x.empty:
            continue
        harm = []
        for _, r in x.iterrows():
            cls = attacked.get(r.seed)
            if cls and r.seed in clean_rec:
                harm.append(last5_recall(clean_rec[r.seed], cls) - last5_recall(r.recall, cls))
        rows.append(dict(condition=c, seeds=len(x), accuracy_last5=ms(x.mean_last5),
                         targeted_harm=(ms(harm) if harm and c != "clean" else "-"),
                         honest_excluded=(ms(x.benign_excl_rate) if c in ("binary", "classaware", "oracle") else "-"),
                         attackers_excl_or_down=(ms(x.attacker_downweight_or_excl_rate) if c in ("binary", "classaware", "oracle") else "-")))
    md += [pd.DataFrame(rows).to_markdown(index=False), "",
           "targeted_harm = recall on the attacked (label-flip source) classes in the clean run minus recall in this condition, last 5 rounds; larger is worse.", ""]
    cl = d[d.condition == "clean"].mean_last5.mean(); no = d[d.condition == "none"].mean_last5.mean()
    orc = d[d.condition == "oracle"].mean_last5.mean()
    md.append(f"Attack harm (clean - none) = {cl-no:.3f}; oracle gain over none = {orc-no:.3f}; oracle gap to clean = {cl-orc:.3f}.")
    # paired classaware vs binary
    b = d[d.condition == "binary"].set_index("seed"); k = d[d.condition == "classaware"].set_index("seed")
    common = sorted(set(b.index) & set(k.index))
    if common:
        diff = [k.loc[s, "mean_last5"] - b.loc[s, "mean_last5"] for s in common]
        md.append(f"Paired class-aware minus binary accuracy per seed: {[round(x, 3) for x in diff]} (mean {np.mean(diff):+.3f}).")
        fd = [b.loc[s, "benign_excl_rate"] - k.loc[s, "benign_excl_rate"] for s in common]
        md.append(f"Paired honest-exclusion reduction (binary minus class-aware) per seed: {[round(x, 3) for x in fd]} (mean {np.mean(fd):+.3f}).")
    # detection by true attack type
    for c in ("binary", "classaware"):
        agg = {}
        for _, r in d[d.condition == c].iterrows():
            for t, (n, dn) in r.by_type.items():
                a_ = agg.setdefault(t, [0, 0]); a_[0] += n; a_[1] += dn
        md.append(f"{c}: share of attacker rounds excluded or down-weighted by true type: " +
                  ", ".join(f"{TYPES[t]} {v[1]/max(v[0],1):.2f} (n={v[0]})" for t, v in sorted(agg.items())))
    md.append("")
(root / "results/pilots/closed2_results.md").write_text("\n".join(md))
print("\n".join(md))
