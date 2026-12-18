# Tests 6-9 (offline): persistence, threshold stability, significance, heterogeneity sweep
Seeds in logs: 5; alphas: [np.float64(0.1), np.float64(0.5), np.float64(100.0)]. Folds: leave-one-seed-out with two calibration seeds.

## Test 9: heterogeneity sweep (no abstention, single+decayed features)
|   alpha |   seeds | benign_fpr    | attack_recall   | macro_f1      | labelflip_recall   | sign_recall   | noise_recall   | stealth_recall   |
|--------:|--------:|:--------------|:----------------|:--------------|:-------------------|:--------------|:---------------|:-----------------|
|   100   |       5 | 0.001 ± 0.001 | 0.994 ± 0.012   | 0.997 ± 0.005 | 0.978 ± 0.044      | 1.000 ± 0.000 | 1.000 ± 0.000  | 1.000 ± 0.000    |
|     0.5 |       5 | 0.023 ± 0.011 | 0.957 ± 0.012   | 0.961 ± 0.011 | 0.846 ± 0.045      | 1.000 ± 0.000 | 1.000 ± 0.000  | 1.000 ± 0.000    |
|     0.1 |       5 | 0.094 ± 0.016 | 0.899 ± 0.043   | 0.857 ± 0.063 | 0.644 ± 0.142      | 1.000 ± 0.000 | 0.987 ± 0.027  | 1.000 ± 0.000    |

## Test 6: persistence k at 5% target, alpha = 0.1 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |       5 | 0.64  | 0.055 ± 0.024 |             0.4 | 0.824 ± 0.055   | 0.566 ± 0.104      | 0.853 ± 0.057 |                     1 |                 0 |
|   2 |       5 | 0.342 | 0.038 ± 0.017 |             0.8 | 0.762 ± 0.041   | 0.506 ± 0.128      | 0.825 ± 0.067 |                     2 |                 0 |
|   3 |       5 | 0.214 | 0.026 ± 0.013 |             1   | 0.655 ± 0.046   | 0.436 ± 0.130      | 0.774 ± 0.067 |                     3 |                 0 |

## Test 6: persistence k at 5% target, alpha = 0.5 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |       5 |     0 | 0.023 ± 0.011 |               1 | 0.957 ± 0.012   | 0.846 ± 0.045      | 0.961 ± 0.011 |                     1 |                 0 |
|   2 |       5 |     0 | 0.004 ± 0.006 |               1 | 0.839 ± 0.014   | 0.730 ± 0.051      | 0.921 ± 0.008 |                     2 |                 0 |
|   3 |       5 |     0 | 0.002 ± 0.005 |               1 | 0.723 ± 0.013   | 0.622 ± 0.048      | 0.859 ± 0.009 |                     3 |                 0 |

## Test 6: persistence k at 5% target, alpha = 100 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |       5 |     0 | 0.001 ± 0.001 |               1 | 0.994 ± 0.012   | 0.978 ± 0.044      | 0.997 ± 0.005 |                     1 |                 0 |
|   2 |       5 |     0 | 0.000 ± 0.000 |               1 | 0.875 ± 0.017   | 0.860 ± 0.060      | 0.941 ± 0.008 |                     2 |                 0 |
|   3 |       5 |     0 | 0.000 ± 0.000 |               1 | 0.756 ± 0.021   | 0.742 ± 0.076      | 0.879 ± 0.012 |                     3 |                 0 |

## Test 7: threshold stability, alpha = 0.1, k = 1
|   target | threshold_choice   |   folds | achieved_fpr   |   within_target |   mean_overshoot | attack_recall   |
|---------:|:-------------------|--------:|:---------------|----------------:|-----------------:|:----------------|
|     0.02 | cal1               |       5 | 0.028 ± 0.031  |             0.6 |            0.008 | 0.685 ± 0.146   |
|     0.02 | cal2               |       5 | 0.018 ± 0.016  |             0.6 |           -0.002 | 0.684 ± 0.068   |
|     0.02 | cal2_cons          |       5 | 0.010 ± 0.013  |             0.8 |           -0.01  | 0.583 ± 0.098   |
|     0.05 | cal1               |       5 | 0.049 ± 0.028  |             0.6 |           -0.001 | 0.812 ± 0.063   |
|     0.05 | cal2               |       5 | 0.055 ± 0.024  |             0.4 |            0.005 | 0.824 ± 0.055   |
|     0.05 | cal2_cons          |       5 | 0.037 ± 0.027  |             0.6 |           -0.013 | 0.738 ± 0.076   |

## Test 7: threshold stability, alpha = 0.5, k = 1
|   target | threshold_choice   |   folds | achieved_fpr   |   within_target |   mean_overshoot | attack_recall   |
|---------:|:-------------------|--------:|:---------------|----------------:|-----------------:|:----------------|
|     0.02 | cal1               |       5 | 0.019 ± 0.015  |             0.6 |           -0.001 | 0.953 ± 0.018   |
|     0.02 | cal2               |       5 | 0.017 ± 0.016  |             0.6 |           -0.003 | 0.949 ± 0.009   |
|     0.02 | cal2_cons          |       5 | 0.015 ± 0.016  |             0.6 |           -0.005 | 0.932 ± 0.020   |
|     0.05 | cal1               |       5 | 0.021 ± 0.013  |             1   |           -0.029 | 0.957 ± 0.012   |
|     0.05 | cal2               |       5 | 0.023 ± 0.011  |             1   |           -0.027 | 0.957 ± 0.012   |
|     0.05 | cal2_cons          |       5 | 0.021 ± 0.014  |             1   |           -0.029 | 0.957 ± 0.012   |

## Test 8: paired Wilcoxon signed-rank tests over seeds (uncorrected p; many comparisons)
|   alpha | comparison                        | metric           |   n_seeds |   mean_diff |   wins |   p_wilcoxon |
|--------:|:----------------------------------|:-----------------|----------:|------------:|-------:|-------------:|
|     0.1 | k=2 minus k=1                     | attack_recall    |         5 |      -0.062 |      1 |       0.125  |
|     0.1 | k=2 minus k=1                     | benign_fpr       |         5 |      -0.017 |      1 |       0.125  |
|     0.1 | k=2 minus k=1                     | labelflip_recall |         5 |      -0.06  |      0 |       0.0625 |
|     0.1 | k=3 minus k=1                     | attack_recall    |         5 |      -0.169 |      0 |       0.0625 |
|     0.1 | k=3 minus k=1                     | benign_fpr       |         5 |      -0.029 |      1 |       0.125  |
|     0.1 | k=3 minus k=1                     | labelflip_recall |         5 |      -0.13  |      0 |       0.0625 |
|     0.5 | k=2 minus k=1                     | attack_recall    |         5 |      -0.118 |      0 |       0.0625 |
|     0.5 | k=2 minus k=1                     | benign_fpr       |         5 |      -0.02  |      0 |       0.0625 |
|     0.5 | k=2 minus k=1                     | labelflip_recall |         5 |      -0.116 |      0 |       0.0625 |
|     0.5 | k=3 minus k=1                     | attack_recall    |         5 |      -0.234 |      0 |       0.0625 |
|     0.5 | k=3 minus k=1                     | benign_fpr       |         5 |      -0.021 |      0 |       0.0625 |
|     0.5 | k=3 minus k=1                     | labelflip_recall |         5 |      -0.224 |      0 |       0.0625 |
|     0.1 | decayed minus single-round        | macro_f1         |         5 |      -0.077 |      0 |       0.0625 |
|     0.1 | decayed minus single-round        | benign_fpr       |         5 |       0.005 |      3 |       0.8125 |
|     0.1 | single+decayed minus single-round | macro_f1         |         5 |      -0.004 |      3 |       1      |
|     0.1 | single+decayed minus single-round | benign_fpr       |         5 |      -0.012 |      1 |       0.125  |
|     0.1 | single+decayed minus decayed      | macro_f1         |         5 |       0.073 |      5 |       0.0625 |
|     0.1 | single+decayed minus decayed      | benign_fpr       |         5 |      -0.017 |      1 |       0.1875 |
|     0.5 | decayed minus single-round        | macro_f1         |         5 |      -0.047 |      0 |       0.0625 |
|     0.5 | decayed minus single-round        | benign_fpr       |         5 |       0.007 |      2 |       1      |
|     0.5 | single+decayed minus single-round | macro_f1         |         5 |       0.009 |      4 |       0.125  |
|     0.5 | single+decayed minus single-round | benign_fpr       |         5 |      -0.004 |      1 |       0.625  |
|     0.5 | single+decayed minus decayed      | macro_f1         |         5 |       0.055 |      5 |       0.0625 |
|     0.5 | single+decayed minus decayed      | benign_fpr       |         5 |      -0.011 |      3 |       0.8125 |

Note: with 6 paired seeds the smallest possible two-sided exact p is 0.031; with 10 seeds it is 0.002.