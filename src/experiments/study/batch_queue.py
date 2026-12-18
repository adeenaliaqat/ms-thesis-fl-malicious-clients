"""Overnight batch runner: ~880 jobs, 6 parallel workers, resumable, keeps the PC awake, stops launching after a deadline.

python batch_queue.py            (run once; re-running resumes and skips finished jobs)
Status: results/overnight/status.txt (updated every 30 s), per-job logs in results/overnight/logs/
"""
import ctypes
import json
import os
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PY = sys.executable
WORKERS = 6
DEADLINE_H = 12.5          # stop launching new jobs after this many hours
MIN_FREE_GB = 3.0
OUT = ROOT / "results/overnight"
LOGS = OUT / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
T0 = time.time()


def keep_awake():
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED


class MEM(ctypes.Structure):
    _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]


def free_gb():
    m = MEM(); m.dwLength = ctypes.sizeof(MEM)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 2**30


def job(tier, name, args, done, env=None):
    return dict(tier=tier, name=name, args=args, done=ROOT / done, env=env or {})


jobs = []
jobs.append(job("0_analysis", "tests5to8", ["src/analysis/offline/persistence_threshold_tests.py"], "results/offline/tests5to8_results.md"))

for al in (0.1, 100):                                              # tier 1: feasibility at the synopsis scale (40 clients, 40 rounds)
    for sc in ("static", "switch"):
        jobs.append(job("1_large_scale", f"large_a{al:g}_{sc}",
                        ["src/experiments/study/generate_runs.py", "--dataset", "mnist", "--alpha", str(al), "--frac", "0.15", "--schedule", sc, "--seed", "0",
                         "--clients", "40", "--rounds", "40", "--local_epochs", "4", "--samples", "1500", "--out", "data/logs/logs_large"],
                        f"data/logs/logs_large/mnist_a{al:g}_f0.15_{sc}_s0.csv"))

CONDS = ["clean", "none", "median", "binary", "binary_soft", "classaware", "oracle"]


def closed(tier, seeds):
    for sd in seeds:
        for al in (0.1, 0.5, 100):
            for c in CONDS:
                jobs.append(job(tier, f"closed_{c}_a{al:g}_s{sd}",
                                ["src/experiments/study/closed_loop_study.py", "--condition", c, "--alpha", str(al), "--seeds", str(sd), "--out", "data/logs/closed3"],
                                f"data/logs/closed3/{c}_a{al:g}_s{sd}.json"))


def grid(tier, seeds, fashion):
    for sd in seeds:
        for al in (100, 0.5, 0.1):
            for sc in ("static", "switch", "alternate"):
                for fr in (0.1, 0.2, 0.3):
                    jobs.append(job(tier, f"grid_a{al:g}_f{fr:g}_{sc}_s{sd}",
                                    ["src/experiments/study/generate_runs.py", "--dataset", "mnist", "--alpha", str(al), "--frac", str(fr), "--schedule", sc, "--seed", str(sd),
                                     "--out", "data/logs/logs_grid"], f"data/logs/logs_grid/mnist_a{al:g}_f{fr:g}_{sc}_s{sd}.csv"))
                if fashion and True:
                    pass
        if fashion:
            for al in (100, 0.5, 0.1):
                for sc in ("static", "switch", "alternate"):
                    jobs.append(job(tier, f"fmnist_a{al:g}_{sc}_s{sd}",
                                    ["src/experiments/study/generate_runs.py", "--dataset", "fmnist", "--alpha", str(al), "--frac", "0.3", "--schedule", sc, "--seed", str(sd),
                                     "--out", "data/logs/logs_fmnist"], f"data/logs/logs_fmnist/fmnist_a{al:g}_f0.3_{sc}_s{sd}.csv"))


def strength(tier, seeds):
    for sd in seeds:
        for al in (0.1, 0.5, 100):
            for s in (0.25, 0.5, 2.0):
                jobs.append(job(tier, f"strength_a{al:g}_x{s:g}_s{sd}",
                                ["src/experiments/study/generate_runs.py", "--dataset", "mnist", "--alpha", str(al), "--frac", "0.3", "--schedule", "switch", "--seed", str(sd),
                                 "--noise_mult", str(2.0 * s), "--stealth_z", str(1.0 * s), "--tag", f"x{s:g}", "--out", "data/logs/logs_strength"],
                                f"data/logs/logs_strength/mnist_a{al:g}_f0.3_switch_s{sd}_x{s:g}.csv"))


def samples(tier, seeds):
    for sd in seeds:
        for al in (0.1, 100):
            for n in (200, 1500):
                jobs.append(job(tier, f"samples_a{al:g}_n{n}_s{sd}",
                                ["src/experiments/study/generate_runs.py", "--dataset", "mnist", "--alpha", str(al), "--frac", "0.3", "--schedule", "switch", "--seed", str(sd),
                                 "--samples", str(n), "--tag", f"n{n}", "--out", "data/logs/logs_samples"],
                                f"data/logs/logs_samples/mnist_a{al:g}_f0.3_switch_s{sd}_n{n}.csv"))


def fedsize(tier, seeds):
    for sd in seeds:
        for al in (0.1, 100):
            for nc, fr in ((10, 0.2), (40, 0.15)):
                jobs.append(job(tier, f"fedsize_a{al:g}_c{nc}_s{sd}",
                                ["src/experiments/study/generate_runs.py", "--dataset", "mnist", "--alpha", str(al), "--frac", str(fr), "--schedule", "switch", "--seed", str(sd),
                                 "--clients", str(nc), "--tag", f"c{nc}", "--out", "data/logs/logs_fedsize"],
                                f"data/logs/logs_fedsize/mnist_a{al:g}_f{fr:g}_switch_s{sd}_c{nc}.csv"))


closed("2_closed_seeds20-29", range(20, 30))
grid("3_grid_fmnist_seeds0-4", range(0, 5), True)
strength("4_attack_strength_sweep", range(0, 8))
samples("5_samples_per_client_sweep", range(0, 8))
fedsize("6_federation_size_sweep", range(0, 6))
closed("7_closed_seeds30-33", range(30, 34))
grid("8_grid_fmnist_seeds5-9", range(5, 10), True)
closed("9_closed_seeds34-37", range(34, 38))
grid("10_grid_seeds10-14", range(10, 15), False)

pending = [j for j in jobs if not j["done"].exists()]
total = len(jobs)
running, failed, retry_used, finished_now = {}, [], set(), 0


def write_status(note=""):
    tiers = {}
    for j in jobs:
        t = tiers.setdefault(j["tier"], dict(total=0, done=0, running=0, failed=0))
        t["total"] += 1
        t["done"] += int(j["done"].exists())
    for p, j in running.items():
        tiers[j["tier"]]["running"] += 1
    for j in failed:
        tiers[j["tier"]]["failed"] += 1
    el = (time.time() - T0) / 3600
    done = sum(t["done"] for t in tiers.values())
    lines = [f"OVERNIGHT STATUS  {time.strftime('%Y-%m-%d %H:%M:%S')}  elapsed {el:.2f} h  free RAM {free_gb():.1f} GB",
             f"jobs done {done}/{total}  running {len(running)}  failed {len(failed)}  {note}", ""]
    lines += [f"{k:28s} done {v['done']:4d}/{v['total']:4d}  running {v['running']}  failed {v['failed']}" for k, v in sorted(tiers.items())]
    (OUT / "status.txt").write_text("\n".join(lines))
    (OUT / "status.json").write_text(json.dumps(dict(elapsed_h=el, done=done, total=total, tiers=tiers), indent=2))


last = 0
queue = list(pending)
while queue or running:
    keep_awake()
    for p in list(running):
        rc = p.poll()
        if rc is not None:
            j = running.pop(p)
            if rc != 0 or not j["done"].exists():
                if j["name"] not in retry_used:
                    retry_used.add(j["name"]); queue.append(j)       # one retry at the end of the queue
                else:
                    failed.append(j)
    deadline = (time.time() - T0) / 3600 > DEADLINE_H
    while queue and len(running) < WORKERS and not deadline and free_gb() > MIN_FREE_GB:
        j = queue.pop(0)
        if j["done"].exists():
            continue
        env = dict(os.environ, OMP_NUM_THREADS=j["env"].get("OMP_NUM_THREADS", "1"), MKL_NUM_THREADS="1")
        lf = open(LOGS / f"{j['name']}.txt", "a")
        running[subprocess.Popen([PY] + j["args"], cwd=str(ROOT), stdout=lf, stderr=lf, env=env, creationflags=0x08000000)] = j
    if deadline and not running:
        break
    if time.time() - last > 30:
        write_status("DEADLINE REACHED: not launching new jobs" if deadline else "")
        last = time.time()
    time.sleep(3)
write_status("FINISHED" if not queue else f"STOPPED at deadline; {len(queue)} jobs not started")
(OUT / "DONE.txt").write_text(time.strftime("%Y-%m-%d %H:%M:%S"))
