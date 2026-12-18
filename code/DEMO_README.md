# Level 1 detector demo

Research prototype. It reads logged federated updates, never blocks anyone, and writes a per-client report for human review.

```
python detector.py train --logs runs/logs_grid --out runs/demo_model.joblib --exclude-seed 0
python detector.py audit --updates runs/logs_grid/mnist_a0.1_f0.2_switch_s0.npz ^
       --truth runs/logs_grid/mnist_a0.1_f0.2_switch_s0.csv --model runs/demo_model.joblib --out runs/demo_report.csv
```

Demo result on held-out seed 0 (alpha 0.1, 4 of 20 attackers, switching schedule): honest accused 3.4%,
attackers caught 95.0%, typed correctly 95.0%, and the clients flagged for review in most rounds were exactly the four true attackers (3, 9, 12, 16).
One run only, so it is an illustration, not evidence. Current features are the base set; peer-similarity features
(see `notes/feature_exp_results.md`) are not yet in the CLI.
