# Overnight large study: results and corrections (2026-12-18)

1,006 jobs, 11.95 h, 0 failures. Source tables: `code/runs/results/analysis_final/` (closed-loop, persistence, significance) and `code/runs/results/analysis_final_v2/` (grid, Fashion-MNIST, sweeps, large scale re-run with corrected macro-F1). Raw updates for every log run are saved as `.npz` next to the CSV, so new features can be computed without re-running training. Detectors: random forest on single-round + decayed features; leave-one-seed-out. Macro-F1 is averaged over attack classes present in the run. Paired Wilcoxon tests are uncorrected; many comparisons.

## Corrections to earlier statements (be ready to say these)
1. **"About half of class-aware's gain over hard exclusion is just a graded response" (Test 3, 4 seeds): wrong.** With 18 seeds, soft binary is not better than hard binary (-0.003, p = 0.93).
2. **Class-aware gain over hard binary: 0.019 (4 seeds) -> 0.008 (18 seeds).** Real but small; 15/18 seeds, p = 0.001.
3. **"Detectors flag 12-14% of honest clients": 4-seed pilot value.** In the large study at alpha 0.1: binary 6.7%, soft binary 6.5%, class-aware 11.7% (closed loop); open-loop detector 6.9% (15 seeds).
4. **Grid macro-F1 at 10% and 20% attackers looked low (0.55-0.8): metric artifact** (absent classes counted as F1 = 0). Corrected values: 0.87-0.93 at alpha 0.1.
5. **Stealth attack "caught 100%" was due to the chosen strength**; at half strength it is missed 5-32% (alpha-dependent), at a quarter 46-81%.

## Closed loop at scale (378 runs, 18 seeds, 30% attackers)
| alpha | clean | none | median | binary | soft | class-aware | oracle |
|---|---|---|---|---|---|---|---|
| 0.1 | 0.943 | 0.854 | 0.687 | 0.914 | 0.910 | 0.922 | 0.936 |
| 0.5 | 0.971 | 0.957 | 0.949 | 0.968 | 0.966 | 0.968 | 0.969 |
| 100 | 0.977 | 0.970 | 0.968 | 0.976 | 0.975 | 0.975 | 0.976 |
- Class-aware minus binary at alpha 0.1: +0.0083, 15/18, p = 0.001; minus soft: +0.0113, 16/18, p < 0.001; soft minus hard: -0.003, p = 0.93.
- At alpha 0.5 and 100 the attack costs 0.014 and 0.007 and class-aware vs binary differ by 0.001 or less (alpha 100: class-aware slightly worse, -0.0003, p = 0.019).
- Honest clients excluded or down-weighted at alpha 0.1: binary 6.7%, soft 6.5%, class-aware 11.7%. Targeted harm (recall drop on attacked classes): none 0.191, median 0.281, binary 0.076, soft 0.069, class-aware 0.058, oracle 0.020 (no significance test run).
- Verdict: naming the attack gives about one accuracy point at strong skew only, with more honest clients down-weighted. Keep as an exploratory result.

## Full MNIST grid (405 runs, 15 seeds; alpha x share x schedule)
Switch schedule, macro-F1 / honest accused / label-flip recall: alpha 0.1: 0.933/2.3%/0.86 (10%), 0.899/3.3%/0.73 (20%), 0.882/6.0%/0.53 (30%); alpha 0.5: 0.980/0.5%/0.93, 0.964/1.2%/0.89, 0.974/0.5%/0.84; alpha 100: 0.999/0.0%/0.99, 0.993/0.0%/0.95, 0.999/0.0%/0.99. Static and alternate similar. Heterogeneity dominates; attacker share mainly hurts label-flip recall and raises false accusations at alpha 0.1.

## Persistence, history designs, threshold stability (15 seeds, frac 0.3)
- Persistence k=2/3 at alpha 0.1: recall -0.112/-0.222 vs k=1 (0/15 seeds better, p < 0.001), delay +k rounds; within-target folds 60% -> 80% -> 87%.
- single+decayed beats single-round: macro-F1 +0.016 (13/15, p = 0.0009), false accusations -0.027 (15/15, p = 0.001); decayed alone is worse than single-round (-0.055, p = 0.0001). History helps only combined with current features.
- Threshold stability: 5% target met in 60-67% of folds; conservative choice (target x 0.6): 80%.
- Sweep (15 seeds): honest accused 6.9% / 1.5% / 0.0% and label-flip recall 0.69 / 0.90 / 0.98 at alpha 0.1 / 0.5 / 100.

## Fashion-MNIST (90 runs, 10 seeds), alpha 0.1
In-domain macro-F1 0.861, honest accused 9.3%, label-flip 0.49. MNIST -> Fashion: 0.834, 8.6%, 0.36. Fashion -> MNIST: 0.876, 10.5%, 0.68. MNIST in-domain: 0.893, 5.7%, 0.66. Findings replicate; label flipping transfers worst.

## Sweeps (detector trained on the standard grid)
- Attack strength (72 runs): noise recall at x0.5: 0.73/0.49/0.09 (alpha 0.1/0.5/100), x0.25: 0.34/0.08/0.006; stealth at x0.5: 0.68/0.95/0.94, x0.25: 0.19/0.48/0.54; sign flip always 1.0. Weak attacks are missed.
- Samples per client (32 runs): label-flip recall at alpha 0.1: 0.475/0.592/0.696 for 200/600/1500; honest accused 3.5/4.5/7.8%.
- Federation size (24 runs): macro-F1 10 clients 0.898 (alpha 0.1), 0.974 (alpha 100); 40 clients 0.901 and 0.804; label-flip at alpha 0.1: 0.56/0.54/0.78 for 10/20/40. At 40 clients and alpha 100 attacks are detected (recall about 1, FPR 0) but types are confused: **unexplained, to investigate**.

## Large scale (4 runs: 40 clients, 40 rounds, 4 epochs, 1500 samples)
About 58 min per run with six in parallel on six cores; final accuracy 0.973-0.990. Detector trained at 20 clients / 20 rounds: alpha 0.1 macro-F1 0.87-0.90, honest accused 4-5%; alpha 100 macro-F1 0.79-0.81, honest accused 7-8% (late rounds unseen in training). Feasible at full size; train detectors on logs of the same scale.

## Earlier offline tests (76 logs, still valid)
Heterogeneity transfer, schedule generalisation and CUSUM reset: see `notes/results/offline_tests_results.md`. Not yet re-run on the large grid.

## What this means for the thesis
- Strong, replicated: heterogeneity is the main difficulty; label flipping is the hardest and is the cost of controlling false accusations; detectors must be matched to heterogeneity, scale and attack strength; switching must be in training data.
- Modest: naming the attack helps accuracy by about a point at strong skew.
- Negative: persistence, decayed-only history, and the untuned CUSUM reset do not help.
- Open: type confusion at 40 clients / alpha 100; late-round false accusations at scale; significance of targeted-harm differences.
