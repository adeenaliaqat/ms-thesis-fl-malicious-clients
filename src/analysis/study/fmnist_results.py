"""Fashion-MNIST: in-domain, MNIST-to-Fashion transfer and Fashion-to-MNIST transfer."""
import pandas as pd

import study_common as C

F = C.load("logs_fmnist")
if F is None:
    C.no_data("fmnist_results.md", "data/logs/logs_fmnist")
    raise SystemExit(0)
M = C.load("logs_grid")
M = M[M.frac == 0.3] if M is not None else None
rows = []
for s in sorted(F.seed.unique())[:6]:
    te = F[F.seed == s]
    if (F.seed != s).sum() > 0:
        rf = C.fit(F[F.seed != s])
        for a, g in te.groupby("alpha"):
            rows.append(dict(setting="Fashion in-domain", alpha=a, seed=s, **C.evaluate(rf, g)))
    if M is not None and len(M):
        rf = C.fit(M)
        for a, g in te.groupby("alpha"):
            rows.append(dict(setting="MNIST -> Fashion", alpha=a, seed=s, **C.evaluate(rf, g)))
        if (F.seed != s).sum() > 0:
            rf = C.fit(F[F.seed != s])
            for a, g in M[M.seed == s].groupby("alpha"):
                rows.append(dict(setting="Fashion -> MNIST", alpha=a, seed=s, **C.evaluate(rf, g)))
        rf = C.fit(M[M.seed != s]) if (M.seed != s).sum() > 0 else None
        if rf is not None:
            for a, g in M[M.seed == s].groupby("alpha"):
                rows.append(dict(setting="MNIST in-domain", alpha=a, seed=s, **C.evaluate(rf, g)))
R = pd.DataFrame(rows)
R.to_csv(C.OUT / "fmnist_folds.csv", index=False)
md = [f"# Fashion-MNIST ({F.file.nunique()} runs)", ""]
for metric in ("macro_f1", "benign_fpr", "recall_labelflip"):
    t = R.pivot_table(index="setting", columns="alpha", values=metric, aggfunc=C.ms)
    md += [f"## {metric}", t.to_markdown(), ""]
C.write("fmnist_results.md", md)
