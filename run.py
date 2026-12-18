"""One entry point for the project: python run.py <command>

  version    print the project version
  check      verify Python and packages
  test       run the attack-library unit checks (no data needed)
  simulate   tiny federated simulation, about 10 s (downloads MNIST on first use)
  analysis   re-run the closed-loop and grid analyses from the CSV/JSON logs in Git (no raw updates needed)
  demo       train the detector without seed 0 and audit one held-out run (needs the raw .npz files, see data/DATA.md)
"""
import importlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
PY = sys.executable


def run(args, env=None):
    print("$", " ".join(str(a) for a in args), flush=True)
    r = subprocess.run([PY] + [str(a) for a in args], cwd=ROOT, env=env)
    if r.returncode:
        sys.exit(r.returncode)


def version():
    from version import __version__
    print(__version__)


def check():
    print("python", sys.version.split()[0])
    bad = []
    for m in ["numpy", "pandas", "scipy", "sklearn", "matplotlib", "tabulate", "joblib", "torch", "torchvision"]:
        try:
            print(f"  {m:12s}", getattr(importlib.import_module(m), "__version__", "ok"))
        except Exception:
            bad.append(m)
            print(f"  {m:12s} MISSING")
    if bad:
        sys.exit("Missing packages. Run: pip install -r requirements.txt")


def test():
    for t in ["test_attacks.py", "test_attacks2.py", "test_attacks3.py"]:
        run([f"tests/{t}"])


def simulate():
    out = "data/_simulate_demo"
    run(["src/experiments/study/generate_runs.py", "--dataset", "mnist", "--alpha", "0.5", "--frac", "0.3", "--schedule", "switch", "--seed", "99",
         "--clients", "8", "--rounds", "4", "--samples", "200", "--local_epochs", "1", "--out", out])
    print(f"\nWrote logs to {out} (CSV features, JSON summary, NPZ raw updates).")


def analysis():
    env = {**os.environ, "RUNS_DIR": "data/logs", "OUT_DIR": "results/analysis_repro", "RF_JOBS": "2", "PYTHONIOENCODING": "utf-8"}
    for s in ["src/analysis/study/closed_loop_results.py", "src/analysis/study/grid_results.py"]:
        run(["-W", "ignore", s], env=env)
    print("\nResults written to results/analysis_repro (closed_results.md, grid_results.md). Compare with results/study.")


def demo():
    grid = ROOT / "data/logs/logs_grid"
    if not list(grid.glob("*.npz")):
        sys.exit("Raw update files not found. Download them (link in data/DATA.md) into data/logs/logs_grid, then run again.")
    model = "data/cache/demo_model.joblib"
    run(["src/detector/detector.py", "train", "--logs", "data/logs/logs_grid", "--out", model, "--exclude-seed", "0"])
    run(["src/detector/detector.py", "audit", "--updates", "data/logs/logs_grid/mnist_a0.1_f0.2_switch_s0.npz", "--truth", "data/logs/logs_grid/mnist_a0.1_f0.2_switch_s0.csv",
         "--model", model, "--out", "results/detector/demo_report.csv"])
    print("\nPer-client, per-round report: results/detector/demo_report.csv")


CMDS = {"version": version, "check": check, "test": test, "simulate": simulate, "analysis": analysis, "demo": demo}
if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in CMDS:
        print(__doc__)
        sys.exit(1)
    CMDS[sys.argv[1]]()
