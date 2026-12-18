"""Waits until 07:00 (local), runs all analyses on whatever data exists, then waits for the overnight batch to finish and runs them again.
Status: results/overnight/schedule_status.txt"""
import ctypes
import datetime as dt
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STATUS = ROOT / "results/overnight/schedule_status.txt"


def say(msg):
    STATUS.write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}\n")


def awake():
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)


def run(out):
    r = subprocess.run([sys.executable, "src/analysis/study/run_all.py", out], cwd=str(ROOT), capture_output=True, text=True)
    (ROOT / out / "scheduler_log.txt").write_text(r.stdout + "\n" + r.stderr)


now = dt.datetime.now()
target = now.replace(hour=7, minute=0, second=0, microsecond=0)
if target <= now:
    target += dt.timedelta(days=1)
while dt.datetime.now() < target:
    awake(); say(f"waiting for 07:00 (target {target:%Y-%m-%d %H:%M})"); time.sleep(30)
say("running morning analysis -> results/analysis_morning")
run("results/analysis_morning")
say("morning analysis done; waiting for the overnight batch to finish (results/overnight/DONE.txt)")
deadline = dt.datetime.now() + dt.timedelta(hours=14)
while not (ROOT / "results/overnight/DONE.txt").exists() and dt.datetime.now() < deadline:
    awake(); time.sleep(60)
say("batch finished or wait expired; running final analysis -> results/study")
run("results/study")
say("final analysis done")
