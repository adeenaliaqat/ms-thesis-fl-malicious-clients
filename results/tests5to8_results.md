# Tests 6-9 (offline): persistence, threshold stability, significance, heterogeneity sweep
Seeds in logs: 10; alphas: [np.float64(0.05), np.float64(0.1), np.float64(0.5), np.float64(1.0), np.float64(100.0)]. Folds: leave-one-seed-out with two calibration seeds.

## Test 9: heterogeneity sweep (no abstention, single+decayed features)
|   alpha |   seeds | benign_fpr    | attack_recall   | macro_f1      | labelflip_recall   | sign_recall   | noise_recall   | stealth_recall   |
|--------:|--------:|:--------------|:----------------|:--------------|:-------------------|:--------------|:---------------|:-----------------|
|  100    |      10 | 0.001 ± 0.001 | 0.995 ± 0.008   | 0.998 ± 0.003 | 0.984 ± 0.026      | 1.000 ± 0.000 | 1.000 ± 0.000  | 1.000 ± 0.000    |
|    1    |       5 | 0.006 ± 0.003 | 0.985 ± 0.011   | 0.988 ± 0.006 | 0.949 ± 0.038      | 1.000 ± 0.000 | 1.000 ± 0.000  | 1.000 ± 0.000    |
|    0.5  |       5 | 0.026 ± 0.019 | 0.972 ± 0.017   | 0.968 ± 0.015 | 0.903 ± 0.059      | 1.000 ± 0.000 | 1.000 ± 0.000  | 1.000 ± 0.000    |
|    0.1  |      10 | 0.093 ± 0.043 | 0.923 ± 0.050   | 0.895 ± 0.036 | 0.743 ± 0.160      | 1.000 ± 0.000 | 0.990 ± 0.030  | 1.000 ± 0.000    |
|    0.05 |       5 | 0.087 ± 0.031 | 0.889 ± 0.022   | 0.889 ± 0.024 | 0.620 ± 0.075      | 1.000 ± 0.000 | 1.000 ± 0.000  | 1.000 ± 0.000    |

## Test 6: persistence k at 5% target, alpha = 0.05 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |       5 | 0.452 | 0.068 ± 0.026 |             0.4 | 0.863 ± 0.044   | 0.574 ± 0.111      | 0.887 ± 0.027 |                     1 |                 0 |
|   2 |       5 | 0.106 | 0.052 ± 0.020 |             0.4 | 0.797 ± 0.034   | 0.517 ± 0.095      | 0.864 ± 0.027 |                     2 |                 0 |
|   3 |       5 | 0.1   | 0.040 ± 0.022 |             0.6 | 0.714 ± 0.041   | 0.440 ± 0.106      | 0.827 ± 0.034 |                     3 |                 0 |

## Test 6: persistence k at 5% target, alpha = 0.1 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |      10 | 0.618 | 0.057 ± 0.038 |             0.5 | 0.880 ± 0.082   | 0.667 ± 0.173      | 0.896 ± 0.058 |                     1 |              0    |
|   2 |      10 | 0.13  | 0.046 ± 0.036 |             0.6 | 0.818 ± 0.082   | 0.621 ± 0.189      | 0.869 ± 0.061 |                     2 |              0    |
|   3 |      10 | 0.114 | 0.034 ± 0.029 |             0.7 | 0.744 ± 0.078   | 0.551 ± 0.187      | 0.837 ± 0.061 |                     3 |              0.02 |

## Test 6: persistence k at 5% target, alpha = 0.5 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |       5 |     0 | 0.026 ± 0.019 |             0.8 | 0.972 ± 0.017   | 0.903 ± 0.059      | 0.968 ± 0.015 |                     1 |                 0 |
|   2 |       5 |     0 | 0.004 ± 0.006 |             1   | 0.888 ± 0.021   | 0.803 ± 0.074      | 0.946 ± 0.008 |                     2 |                 0 |
|   3 |       5 |     0 | 0.001 ± 0.003 |             1   | 0.812 ± 0.022   | 0.726 ± 0.076      | 0.909 ± 0.010 |                     3 |                 0 |

## Test 6: persistence k at 5% target, alpha = 1 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |       5 |     0 | 0.006 ± 0.003 |               1 | 0.985 ± 0.011   | 0.949 ± 0.038      | 0.988 ± 0.006 |                     1 |                 0 |
|   2 |       5 |     0 | 0.000 ± 0.000 |               1 | 0.907 ± 0.014   | 0.866 ± 0.049      | 0.958 ± 0.006 |                     2 |                 0 |
|   3 |       5 |     0 | 0.000 ± 0.000 |               1 | 0.832 ± 0.014   | 0.794 ± 0.049      | 0.920 ± 0.007 |                     3 |                 0 |

## Test 6: persistence k at 5% target, alpha = 100 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |      10 |     0 | 0.001 ± 0.001 |               1 | 0.995 ± 0.008   | 0.984 ± 0.026      | 0.998 ± 0.003 |                     1 |                 0 |
|   2 |      10 |     0 | 0.000 ± 0.000 |               1 | 0.918 ± 0.013   | 0.903 ± 0.043      | 0.962 ± 0.006 |                     2 |                 0 |
|   3 |      10 |     0 | 0.000 ± 0.000 |               1 | 0.840 ± 0.018   | 0.821 ± 0.061      | 0.924 ± 0.009 |                     3 |                 0 |

## Test 7: threshold stability, alpha = 0.05, k = 1
|   target | threshold_choice   |   folds | achieved_fpr   |   within_target |   mean_overshoot | attack_recall   |
|---------:|:-------------------|--------:|:---------------|----------------:|-----------------:|:----------------|
|     0.02 | cal1               |       5 | 0.033 ± 0.033  |             0.6 |            0.013 | 0.772 ± 0.124   |
|     0.02 | cal2               |       5 | 0.025 ± 0.022  |             0.6 |            0.005 | 0.759 ± 0.117   |
|     0.02 | cal2_cons          |       5 | 0.020 ± 0.021  |             0.6 |            0     | 0.708 ± 0.158   |
|     0.05 | cal1               |       5 | 0.064 ± 0.034  |             0.4 |            0.014 | 0.856 ± 0.054   |
|     0.05 | cal2               |       5 | 0.068 ± 0.026  |             0.4 |            0.018 | 0.863 ± 0.044   |
|     0.05 | cal2_cons          |       5 | 0.040 ± 0.027  |             0.8 |           -0.01  | 0.806 ± 0.085   |

## Test 7: threshold stability, alpha = 0.1, k = 1
|   target | threshold_choice   |   folds | achieved_fpr   |   within_target |   mean_overshoot | attack_recall   |
|---------:|:-------------------|--------:|:---------------|----------------:|-----------------:|:----------------|
|     0.02 | cal1               |      10 | 0.034 ± 0.039  |             0.5 |            0.014 | 0.824 ± 0.102   |
|     0.02 | cal2               |      10 | 0.027 ± 0.025  |             0.4 |            0.007 | 0.821 ± 0.087   |
|     0.02 | cal2_cons          |      10 | 0.016 ± 0.021  |             0.9 |           -0.004 | 0.790 ± 0.091   |
|     0.05 | cal1               |      10 | 0.059 ± 0.046  |             0.6 |            0.009 | 0.878 ± 0.089   |
|     0.05 | cal2               |      10 | 0.057 ± 0.038  |             0.5 |            0.007 | 0.880 ± 0.082   |
|     0.05 | cal2_cons          |      10 | 0.034 ± 0.027  |             0.9 |           -0.016 | 0.842 ± 0.081   |

## Test 7: threshold stability, alpha = 0.5, k = 1
|   target | threshold_choice   |   folds | achieved_fpr   |   within_target |   mean_overshoot | attack_recall   |
|---------:|:-------------------|--------:|:---------------|----------------:|-----------------:|:----------------|
|     0.02 | cal1               |       5 | 0.017 ± 0.020  |             0.8 |           -0.003 | 0.968 ± 0.022   |
|     0.02 | cal2               |       5 | 0.017 ± 0.020  |             0.8 |           -0.003 | 0.967 ± 0.023   |
|     0.02 | cal2_cons          |       5 | 0.014 ± 0.021  |             0.8 |           -0.006 | 0.957 ± 0.033   |
|     0.05 | cal1               |       5 | 0.026 ± 0.019  |             0.8 |           -0.024 | 0.972 ± 0.017   |
|     0.05 | cal2               |       5 | 0.026 ± 0.019  |             0.8 |           -0.024 | 0.972 ± 0.017   |
|     0.05 | cal2_cons          |       5 | 0.019 ± 0.019  |             0.8 |           -0.031 | 0.968 ± 0.022   |

## Test 8: paired Wilcoxon signed-rank tests over seeds (uncorrected p; many comparisons)
|   alpha | comparison                        | metric           |   n_seeds |   mean_diff |   wins |   p_wilcoxon |
|--------:|:----------------------------------|:-----------------|----------:|------------:|-------:|-------------:|
|    0.1  | k=2 minus k=1                     | attack_recall    |        10 |      -0.062 |      0 |       0.002  |
|    0.1  | k=2 minus k=1                     | benign_fpr       |        10 |      -0.011 |      3 |       0.2031 |
|    0.1  | k=2 minus k=1                     | labelflip_recall |        10 |      -0.046 |      2 |       0.0527 |
|    0.1  | k=3 minus k=1                     | attack_recall    |        10 |      -0.136 |      0 |       0.002  |
|    0.1  | k=3 minus k=1                     | benign_fpr       |        10 |      -0.023 |      2 |       0.0293 |
|    0.1  | k=3 minus k=1                     | labelflip_recall |        10 |      -0.116 |      1 |       0.0059 |
|    0.5  | k=2 minus k=1                     | attack_recall    |         5 |      -0.083 |      0 |       0.0625 |
|    0.5  | k=2 minus k=1                     | benign_fpr       |         5 |      -0.022 |      0 |       0.125  |
|    0.5  | k=2 minus k=1                     | labelflip_recall |         5 |      -0.1   |      0 |       0.0625 |
|    0.5  | k=3 minus k=1                     | attack_recall    |         5 |      -0.16  |      0 |       0.0625 |
|    0.5  | k=3 minus k=1                     | benign_fpr       |         5 |      -0.025 |      0 |       0.125  |
|    0.5  | k=3 minus k=1                     | labelflip_recall |         5 |      -0.177 |      0 |       0.0625 |
|    0.05 | k=2 minus k=1                     | attack_recall    |         5 |      -0.067 |      0 |       0.0625 |
|    0.05 | k=2 minus k=1                     | benign_fpr       |         5 |      -0.016 |      0 |       0.0625 |
|    0.05 | k=2 minus k=1                     | labelflip_recall |         5 |      -0.057 |      1 |       0.1875 |
|    0.05 | k=3 minus k=1                     | attack_recall    |         5 |      -0.149 |      0 |       0.0625 |
|    0.05 | k=3 minus k=1                     | benign_fpr       |         5 |      -0.028 |      0 |       0.0625 |
|    0.05 | k=3 minus k=1                     | labelflip_recall |         5 |      -0.134 |      0 |       0.125  |
|    0.1  | decayed minus single-round        | macro_f1         |        10 |      -0.033 |      1 |       0.0039 |
|    0.1  | decayed minus single-round        | benign_fpr       |        10 |      -0.01  |      4 |       0.334  |
|    0.1  | single+decayed minus single-round | macro_f1         |        10 |       0.01  |      9 |       0.0039 |
|    0.1  | single+decayed minus single-round | benign_fpr       |        10 |      -0.017 |      1 |       0.0117 |
|    0.1  | single+decayed minus decayed      | macro_f1         |        10 |       0.043 |     10 |       0.002  |
|    0.1  | single+decayed minus decayed      | benign_fpr       |        10 |      -0.007 |      4 |       0.3223 |
|    0.5  | decayed minus single-round        | macro_f1         |         6 |      -0.018 |      1 |       0.0625 |
|    0.5  | decayed minus single-round        | benign_fpr       |         6 |       0.01  |      5 |       0.2188 |
|    0.5  | single+decayed minus single-round | macro_f1         |         6 |       0.009 |      6 |       0.0312 |
|    0.5  | single+decayed minus single-round | benign_fpr       |         6 |      -0.01  |      0 |       0.0625 |
|    0.5  | single+decayed minus decayed      | macro_f1         |         6 |       0.027 |      6 |       0.0312 |
|    0.5  | single+decayed minus decayed      | benign_fpr       |         6 |      -0.02  |      1 |       0.0625 |
|    0.05 | decayed minus single-round        | macro_f1         |         6 |      -0.041 |      0 |       0.0312 |
|    0.05 | decayed minus single-round        | benign_fpr       |         6 |       0.004 |      3 |       0.8438 |
|    0.05 | single+decayed minus single-round | macro_f1         |         6 |       0.008 |      4 |       0.4375 |
|    0.05 | single+decayed minus single-round | benign_fpr       |         6 |      -0.018 |      1 |       0.0938 |
|    0.05 | single+decayed minus decayed      | macro_f1         |         6 |       0.049 |      6 |       0.0312 |
|    0.05 | single+decayed minus decayed      | benign_fpr       |         6 |      -0.021 |      0 |       0.0312 |

Note: with 6 paired seeds the smallest possible two-sided exact p is 0.031; with 10 seeds it is 0.002.