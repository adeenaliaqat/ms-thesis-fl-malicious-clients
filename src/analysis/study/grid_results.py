"""Full MNIST grid (alpha x attacker share x schedule): leave-one-seed-out detector performance."""
import pandas as pd

from study_common import fit, evaluate, ms, write, no_data

df = load = None
from study_common import load as _load
df = _load("logs_grid")
if df is None:
    no_data("grid_results.md", "data/logs/logs_grid")
    raise SystemExit(0)
seeds = sorted(df.seed.unique())
test_seeds = seeds[::max(1, len(seeds) // 6)][:6]
rows = []
for s in test_seeds:
    if (df.seed != s).sum() == 0:
        continue
    rf = fit(df[df.seed != s])
    for (a, f, sc), g in df[df.seed == s].groupby(["alpha", "frac", "schedule"]):
        rows.append(dict(alpha=a, frac=f, schedule=sc, seed=s, **evaluate(rf, g)))
R = pd.DataFrame(rows)
R.to_csv(__import__("study_common").OUT / "grid_folds.csv", index=False)
md = [f"# MNIST grid (leave-one-seed-out; {df.file.nunique()} runs, {len(seeds)} seeds, test seeds {test_seeds})", ""]
for metric in ("macro_f1", "benign_fpr", "recall_labelflip", "recall_stealth"):
    for sc in sorted(R.schedule.unique()):
        t = R[R.schedule == sc].pivot_table(index="alpha", columns="frac", values=metric, aggfunc=ms)
        md += [f"## {metric}, schedule = {sc} (rows alpha, columns attacker share)", t.to_markdown(), ""]
t = R.groupby(["alpha", "schedule"]).agg(macro_f1=("macro_f1", ms), benign_fpr=("benign_fpr", ms), labelflip=("recall_labelflip", ms)).reset_index()
md += ["## By alpha and schedule (all shares)", t.to_markdown(index=False)]
write("grid_results.md", md)
