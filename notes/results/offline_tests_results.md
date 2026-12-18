# Offline tests on the 76 existing logs (run 2026-12-17 night)

Source files: `code/runs/results/tests5to8_results.md` (Tests 6-9), `code/runs/results/transfer_results.md`, `code/runs/results/change_detection_results.md`. All offline, leave-one-seed-out, MNIST logs from the v2 attack design (30% attackers, 4 types). Not yet significance-tested except where stated. The overnight batch (about 1,000 jobs) will add larger and more varied data; re-run these on it in the morning.

## Test 6: persistence rule (flag only after k consecutive rounds), equal 5% false-accusation target, alpha 0.1, 10 seeds
| k | recall | label-flip recall | macro-F1 | median delay (rounds) |
|---|---|---|---|---|
| 1 | 0.880 | 0.667 | 0.896 | 1 |
| 2 | 0.818 | 0.621 | 0.869 | 2 |
| 3 | 0.744 | 0.551 | 0.837 | 3 |
Verdict: **persistence does not help.** At the same false-accusation target, requiring more consecutive rounds lowers recall and adds delay. It is a pure trade-off, not an improvement. (Same pattern at alpha 0.05, 0.5, 1, 100.)

## Test 7: threshold stability (calibration seeds)
Thresholds chosen on calibration seeds hit the target false-accusation rate in only about 50-70% of folds at alpha 0.1; a conservative choice (target x 0.6) raised coverage (0.4 to 0.8 at alpha 0.05, 5% target) at the cost of some recall. Calibration is approximate; no guarantee can be claimed.

## Test 9: heterogeneity sweep (no abstention)
| alpha | macro-F1 | honest flagged | label-flip recall |
|---|---|---|---|
| 100 | 0.998 | 0.1% | 0.984 |
| 1 | 0.988 | 0.6% | 0.949 |
| 0.5 | 0.968 | 2.6% | 0.903 |
| 0.1 | 0.895 | 9.3% | 0.743 |
| 0.05 | 0.889 | 8.7% | 0.620 |
Verdict: monotone degradation with skew; supports H1. (Alphas 1, 0.5 and 0.05 have only 5 usable folds: test seed 5 had no calibration seeds for them.)

## Test 10: heterogeneity transfer (train on one alpha set, test on another), 5 test seeds
| train \ test alpha | 0.05 | 0.1 | 0.5 | 1 | 100 |
|---|---|---|---|---|---|
| matched | 0.858 | 0.889 | 0.966 | 0.988 | 0.999 |
| alpha 100 only | 0.399 | 0.489 | 0.884 | 0.932 | 0.999 |
| alpha 1 and 0.5 | 0.631 | 0.707 | 0.967 | 0.988 | 0.964 |
| alpha 0.1 and 0.05 | 0.890 | 0.909 | 0.952 | 0.947 | 0.847 |
(macro-F1.) Honest flagged when trained on alpha 100 only and tested at alpha 0.1 or 0.05: **52% and 58%**. Trained on strong skew and tested on near-IID: macro-F1 0.847 with **label-flip recall only 0.36**.
Verdict: **a detector must be trained and calibrated for the operating level of heterogeneity.** One trained on near-IID data accuses over half of honest skewed clients; one trained on skewed data misses most label flips elsewhere. Strong support for the "bad vs different" framing.

## Test 11: schedule generalisation (macro-F1)
| alpha | train static, test switch | train switch, test switch | train both, test switch |
|---|---|---|---|
| 0.1 | 0.814 | 0.886 | 0.894 |
| 0.5 | 0.904 | 0.955 | 0.960 |
Training on static attackers only loses about 5-8 points on switching attackers; training on switching attackers loses nothing on static ones (0.859 vs 0.869 at alpha 0.1, 0.964 vs 0.965 at alpha 0.5). Verdict: **switching must be in the training data**; supports the thesis' focus on switching.

## Test 12: change detection (adaptive history reset), switch schedule, 5 seeds, post-switch macro-F1 (rounds 11-15)
| design | alpha 0.1 | alpha 0.5 | alpha 100 |
|---|---|---|---|
| single-round | 0.902 | 0.977 | 1.000 |
| short window | 0.817 | 0.932 | 0.972 |
| cumulative | 0.682 | 0.875 | 0.961 |
| decayed | 0.770 | 0.882 | 0.992 |
| decayed + CUSUM reset (k0.5, h2) | 0.774 | 0.932 | 0.947 |
Only the most sensitive setting (k 0.5, h 2) triggered resets (0.15 per client); the other two never fired and equal plain decayed. The reset recovered most of the cumulative loss at alpha 0.5 (0.875 to 0.932), did nothing at alpha 0.1, and hurt at alpha 100 (false resets, 0.947). Single-round is best after a switch but has the highest false-accusation rate (0.092 vs 0.070-0.076 at alpha 0.1).
Verdict: **no history design beats single-round after a switch; history trades recall for fewer false accusations.** The CUSUM reset as implemented (fixed, untuned parameters) is a weak improvement at most; tuning or a better statistic is future work.

## What these add to the thesis story
- Identifiability limit is graded and measurable (Test 9) and depends on matching the detector to the heterogeneity level (Test 10).
- Switching matters for training and evaluation (Test 11), and history design involves a trade-off, not a win (Tests 6, 12).
- Honest negative results: persistence does not help; CUSUM reset (untuned) is marginal.
