# Detector check and stress audits (MNIST-trained demo model, seed 0 held out)

Model: `runs/cache/demo_model.joblib`, trained on the MNIST grid without seed 0, base features, abstain below 0.5, review flag if accused in 2 of the last 3 rounds and in more than half the rounds.

## Correctness
Feature parity between the CLI (computed from saved raw updates) and the logged CSV features: max absolute difference 0.0015 (float16 storage). The CLI path is faithful.

## In-distribution held-out audit (27 seed-0 grid runs)
| alpha | honest rounds accused | attacker rounds caught | typed correctly | review flags TP / FP / FN |
|---|---|---|---|---|
| 0.1 | 1.7% | 92.6% | 92.4% | 36 / 0 / 0 |
| 0.5 | 2.2% | 95.2% | 95.2% | 36 / 0 / 0 |
| 100 | 0.0% | 98.3% | 98.3% | 36 / 0 / 0 |

Static, switch and alternate schedules: honest accused 1.3 to 1.4%, caught 95 to 96%. Client-level flags: 108 of 108 attackers found, 0 honest clients flagged. Caveat: one held-out seed, same simulator and attack settings as training.

## Out-of-distribution stress (same model, no retraining)
| logs | alpha | n runs | honest rounds accused | attacker rounds caught | flags TP / FP / FN |
|---|---|---|---|---|---|
| Fashion-MNIST | 0.1 | 30 | 7.8% | 82.3% | 145 / 23 / 35 |
| Fashion-MNIST | 0.5 | 30 | 1.3% | 89.9% | 167 / 3 / 13 |
| Fashion-MNIST | 100 | 30 | 0.0% | 93.3% | 170 / 0 / 10 |
| Half/other strengths | 0.1 | 24 | 2.3% | 68.3% | 88 / 1 / 56 |
| Half/other strengths | 100 | 24 | 0.0% | 80.5% | 98 / 0 / 46 |
| 200/1500 samples | 0.1 | 16 | 5.7% | 89.2% | 87 / 10 / 9 |
| Federation size | 0.1 | 12 | 2.7% | 85.3% | 44 / 2 / 4 |
| Large (40 clients) | 100 | 2 | 8.6% | 97.3% | 12 / 2 / 0 |

Reading: in-domain it works; weakened attacks are missed (recall 0.68 to 0.80), a new dataset at strong skew raises false accusations to about 8% with 23 honest clients flagged, and at large scale the honest-accused rate rises even near IID. This matches the earlier transfer findings: a detector must be calibrated on the target setting. Honest limits, not failures.
