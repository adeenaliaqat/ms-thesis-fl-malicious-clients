"""Large-scale feasibility (40 clients, 40 rounds, 4 local epochs, 1500 samples): timings and detector transfer from the 20-client grid."""
import json

import pandas as pd

import study_common as C

L = C.load("logs_large")
if L is None:
    C.no_data("large_results.md", "data/logs/logs_large")
    raise SystemExit(0)
meta = []
for f in sorted((C.RUNS / "logs_large").glob("*.json")):
    d = json.loads(f.read_text())
    meta.append(dict(run=f.stem, alpha=d["alpha"], schedule=d["schedule"], clients=d["clients"], rounds=d["rounds"], local_epochs=d["local_epochs"],
                     samples=d["samples"], minutes=round(d["sec"] / 60, 1), final_acc=round(d["final_acc"], 3)))
M = C.load("logs_grid")
rows = []
if M is not None:
    rf = C.fit(M)
    for file, g in L.groupby("file"):
        rows.append(dict(run=file, alpha=g.alpha.iloc[0], schedule=g.schedule.iloc[0], **C.evaluate(rf, g)))
md = [f"# Large scale ({L.file.nunique()} runs)", "", "## Run times and final accuracy (wall time under heavy CPU sharing; not a clean benchmark)",
      pd.DataFrame(meta).to_markdown(index=False), ""]
if rows:
    md += ["## Detector trained on the 20-client grid, tested at 40 clients / 40 rounds", pd.DataFrame(rows).round(3).to_markdown(index=False)]
C.write("large_results.md", md)
