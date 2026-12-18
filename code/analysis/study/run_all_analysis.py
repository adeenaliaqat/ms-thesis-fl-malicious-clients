"""Run every analysis on whatever data exists and write a combined summary.

python run_all_analysis.py <out_dir_relative_to_code>      e.g. runs/results/analysis_morning
"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
out = sys.argv[1] if len(sys.argv) > 1 else "runs/results/analysis"
(ROOT / out).mkdir(parents=True, exist_ok=True)
env = dict(os.environ, OUT_DIR=out, RF_JOBS=os.environ.get("RF_JOBS", "2"), OMP_NUM_THREADS="2")
steps = [("closed-loop at scale", ["analysis/study/an_closed.py"]), ("MNIST grid", ["analysis/study/an_grid.py"]), ("Fashion-MNIST", ["analysis/study/an_fmnist.py"]),
         ("sweeps (strength, samples, federation size)", ["analysis/study/an_sweeps.py"]), ("large scale", ["analysis/study/an_large.py"]),
         ("persistence / abstention / significance / heterogeneity on the grid", ["analysis/offline/tests5to8.py"])]
parts, report = [], []
for title, args in steps:
    t0 = time.time()
    e = dict(env)
    if args[0] == "analysis/offline/tests5to8.py":
        e.update(LOG_DIRS="runs/logs/logs_grid" if not os.environ.get("RUNS_DIR") else os.environ["RUNS_DIR"] + "/logs_grid", OUT_TAG="_grid", FRAC="0.3")
    r = subprocess.run([sys.executable] + args, cwd=str(ROOT), env=e, capture_output=True, text=True)
    status = "ok" if r.returncode == 0 else f"FAILED (exit {r.returncode})"
    report.append(f"- {title}: {status} in {time.time()-t0:.0f}s")
    if r.returncode != 0:
        report.append("  ```\n  " + "\n  ".join(r.stderr.strip().splitlines()[-6:]) + "\n  ```")
summary = ["# Analysis run " + time.strftime("%Y-%m-%d %H:%M:%S"), "", *report, "", "Result files in this folder: closed_results.md, grid_results.md, fmnist_results.md, sweeps_results.md, large_results.md, tests5to8_grid_results.md"]
(ROOT / out / "SUMMARY.md").write_text("\n".join(summary))
print("\n".join(summary))
