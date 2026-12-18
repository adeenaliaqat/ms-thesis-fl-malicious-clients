# Level 1 detector prototype

Research prototype. It reads logged federated updates, never blocks anyone, and writes a per-client, per-round report (class probabilities, an "uncertain" flag when confidence is below a threshold, and a flag for human review when a client is accused in at least 2 of the last 3 rounds).

Run from the `src/` folder, or use `python run.py demo` from the repository root.

```
python detector/detector.py train --logs data/logs/logs_grid --out data/cache/demo_model.joblib --exclude-seed 0
python detector/detector.py audit --updates data/logs/logs_grid/mnist_a0.1_f0.2_switch_s0.npz --truth data/logs/logs_grid/mnist_a0.1_f0.2_switch_s0.csv --model data/cache/demo_model.joblib --out results/detector/demo_report.csv
```

`--truth` is optional and only used to score the audit. The raw `.npz` files are needed (see `data/DATA.md`).

Other scripts in this folder: `audit_check.py` (parity with the logged features and a held-out audit of 27 runs) and `stress_test.py` (the same model on Fashion-MNIST, other attack strengths, sample counts and federation sizes). Results: `docs/notes/results/detector_check_results.md`.

Demo result on held-out seed 0 (alpha 0.1, 4 of 20 attackers, switching schedule): honest accused 3.4%, attackers caught 95.0%, typed correctly 95.0%, and the clients flagged for review in most rounds were exactly the four true attackers (3, 9, 12, 16). One run only, so it is an illustration, not evidence. The CLI uses the base feature set; the peer-similarity features (`docs/notes/results/offline/feature_exp_results.md`) are not yet in it.
