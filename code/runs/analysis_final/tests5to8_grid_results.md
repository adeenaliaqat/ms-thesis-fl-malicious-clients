# Tests 6-9 (offline): persistence, threshold stability, significance, heterogeneity sweep
Seeds in logs: 15; alphas: [np.float64(0.1), np.float64(0.5), np.float64(100.0)]. Folds: leave-one-seed-out with two calibration seeds.

## Test 9: heterogeneity sweep (no abstention, single+decayed features)
|   alpha |   seeds | benign_fpr    | attack_recall   | macro_f1      | labelflip_recall   | sign_recall   | noise_recall   | stealth_recall   |
|--------:|--------:|:--------------|:----------------|:--------------|:-------------------|:--------------|:---------------|:-----------------|
|   100   |      15 | 0.000 ± 0.001 | 0.994 ± 0.012   | 0.997 ± 0.006 | 0.980 ± 0.045      | 0.999 ± 0.003 | 1.000 ± 0.000  | 1.000 ± 0.000    |
|     0.5 |      15 | 0.015 ± 0.010 | 0.972 ± 0.013   | 0.973 ± 0.009 | 0.899 ± 0.046      | 1.000 ± 0.000 | 1.000 ± 0.000  | 1.000 ± 0.000    |
|     0.1 |      15 | 0.069 ± 0.038 | 0.911 ± 0.044   | 0.900 ± 0.044 | 0.689 ± 0.140      | 1.000 ± 0.000 | 0.984 ± 0.058  | 1.000 ± 0.000    |

## Test 6: persistence k at 5% target, alpha = 0.1 (two calibration seeds)
|   k |   folds |      tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|---------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |      15 | 0.477333 | 0.054 ± 0.041 |            0.6  | 0.893 ± 0.055   | 0.646 ± 0.165      | 0.900 ± 0.044 |                     1 |              0    |
|   2 |      15 | 0.123333 | 0.036 ± 0.031 |            0.8  | 0.781 ± 0.050   | 0.557 ± 0.152      | 0.857 ± 0.047 |                     2 |              0.01 |
|   3 |      15 | 0.076    | 0.026 ± 0.028 |            0.87 | 0.671 ± 0.046   | 0.475 ± 0.129      | 0.803 ± 0.046 |                     3 |              0.01 |

## Test 6: persistence k at 5% target, alpha = 0.5 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |      15 |     0 | 0.015 ± 0.010 |               1 | 0.972 ± 0.013   | 0.899 ± 0.046      | 0.973 ± 0.009 |                     1 |                 0 |
|   2 |      15 |     0 | 0.003 ± 0.005 |               1 | 0.850 ± 0.014   | 0.777 ± 0.054      | 0.927 ± 0.007 |                     2 |                 0 |
|   3 |      15 |     0 | 0.001 ± 0.002 |               1 | 0.732 ± 0.014   | 0.663 ± 0.055      | 0.865 ± 0.008 |                     3 |                 0 |

## Test 6: persistence k at 5% target, alpha = 100 (two calibration seeds)
|   k |   folds |   tau | benign_fpr    |   within_target | attack_recall   | labelflip_recall   | macro_f1      |   median_delay_rounds |   never_recovered |
|----:|--------:|------:|:--------------|----------------:|:----------------|:-------------------|:--------------|----------------------:|------------------:|
|   1 |      15 |     0 | 0.000 ± 0.001 |               1 | 0.994 ± 0.012   | 0.980 ± 0.045      | 0.997 ± 0.006 |                     1 |                 0 |
|   2 |      15 |     0 | 0.000 ± 0.000 |               1 | 0.873 ± 0.020   | 0.857 ± 0.069      | 0.940 ± 0.010 |                     2 |                 0 |
|   3 |      15 |     0 | 0.000 ± 0.000 |               1 | 0.755 ± 0.021   | 0.741 ± 0.075      | 0.878 ± 0.012 |                     3 |                 0 |

## Test 7: threshold stability, alpha = 0.1, k = 1
|   target | threshold_choice   |   folds | achieved_fpr   |   within_target |   mean_overshoot | attack_recall   |
|---------:|:-------------------|--------:|:---------------|----------------:|-----------------:|:----------------|
|     0.02 | cal1               |      15 | 0.032 ± 0.045  |            0.67 |            0.012 | 0.845 ± 0.064   |
|     0.02 | cal2               |      15 | 0.026 ± 0.036  |            0.6  |            0.006 | 0.838 ± 0.072   |
|     0.02 | cal2_cons          |      15 | 0.019 ± 0.030  |            0.8  |           -0.001 | 0.811 ± 0.076   |
|     0.05 | cal1               |      15 | 0.049 ± 0.041  |            0.67 |           -0.001 | 0.888 ± 0.051   |
|     0.05 | cal2               |      15 | 0.054 ± 0.041  |            0.6  |            0.004 | 0.893 ± 0.055   |
|     0.05 | cal2_cons          |      15 | 0.036 ± 0.040  |            0.8  |           -0.014 | 0.863 ± 0.062   |

## Test 7: threshold stability, alpha = 0.5, k = 1
|   target | threshold_choice   |   folds | achieved_fpr   |   within_target |   mean_overshoot | attack_recall   |
|---------:|:-------------------|--------:|:---------------|----------------:|-----------------:|:----------------|
|     0.02 | cal1               |      15 | 0.013 ± 0.011  |            0.73 |           -0.007 | 0.969 ± 0.014   |
|     0.02 | cal2               |      15 | 0.015 ± 0.008  |            0.73 |           -0.005 | 0.972 ± 0.013   |
|     0.02 | cal2_cons          |      15 | 0.011 ± 0.009  |            0.73 |           -0.009 | 0.966 ± 0.012   |
|     0.05 | cal1               |      15 | 0.015 ± 0.010  |            1    |           -0.035 | 0.972 ± 0.013   |
|     0.05 | cal2               |      15 | 0.015 ± 0.010  |            1    |           -0.035 | 0.972 ± 0.013   |
|     0.05 | cal2_cons          |      15 | 0.015 ± 0.010  |            1    |           -0.035 | 0.972 ± 0.013   |

## Test 8: paired Wilcoxon signed-rank tests over seeds (uncorrected p; many comparisons)
|   alpha | comparison                        | metric           |   n_seeds |   mean_diff |   wins |   p_wilcoxon |
|--------:|:----------------------------------|:-----------------|----------:|------------:|-------:|-------------:|
|     0.1 | k=2 minus k=1                     | attack_recall    |        15 |      -0.112 |      0 |       0.0007 |
|     0.1 | k=2 minus k=1                     | benign_fpr       |        15 |      -0.018 |      1 |       0.001  |
|     0.1 | k=2 minus k=1                     | labelflip_recall |        15 |      -0.089 |      1 |       0.0008 |
|     0.1 | k=3 minus k=1                     | attack_recall    |        15 |      -0.222 |      0 |       0.0007 |
|     0.1 | k=3 minus k=1                     | benign_fpr       |        15 |      -0.028 |      0 |       0.0007 |
|     0.1 | k=3 minus k=1                     | labelflip_recall |        15 |      -0.171 |      1 |       0.0008 |
|     0.5 | k=2 minus k=1                     | attack_recall    |        15 |      -0.122 |      0 |       0.0006 |
|     0.5 | k=2 minus k=1                     | benign_fpr       |        15 |      -0.012 |      0 |       0.0006 |
|     0.5 | k=2 minus k=1                     | labelflip_recall |        15 |      -0.121 |      0 |       0.0004 |
|     0.5 | k=3 minus k=1                     | attack_recall    |        15 |      -0.24  |      0 |       0.0006 |
|     0.5 | k=3 minus k=1                     | benign_fpr       |        15 |      -0.014 |      0 |       0.0006 |
|     0.5 | k=3 minus k=1                     | labelflip_recall |        15 |      -0.235 |      0 |       0.0006 |
|     0.1 | decayed minus single-round        | macro_f1         |        15 |      -0.055 |      0 |       0.0001 |
|     0.1 | decayed minus single-round        | benign_fpr       |        15 |      -0.013 |      3 |       0.0132 |
|     0.1 | single+decayed minus single-round | macro_f1         |        15 |       0.016 |     13 |       0.0009 |
|     0.1 | single+decayed minus single-round | benign_fpr       |        15 |      -0.027 |      0 |       0.001  |
|     0.1 | single+decayed minus decayed      | macro_f1         |        15 |       0.071 |     15 |       0.0001 |
|     0.1 | single+decayed minus decayed      | benign_fpr       |        15 |      -0.014 |      2 |       0.0029 |
|     0.5 | decayed minus single-round        | macro_f1         |        15 |      -0.037 |      0 |       0.0001 |
|     0.5 | decayed minus single-round        | benign_fpr       |        15 |       0.005 |      6 |       0.3453 |
|     0.5 | single+decayed minus single-round | macro_f1         |        15 |       0.011 |     15 |       0.0001 |
|     0.5 | single+decayed minus single-round | benign_fpr       |        15 |      -0.008 |      1 |       0.0019 |
|     0.5 | single+decayed minus decayed      | macro_f1         |        15 |       0.048 |     15 |       0.0001 |
|     0.5 | single+decayed minus decayed      | benign_fpr       |        15 |      -0.013 |      2 |       0.0107 |

Note: with 6 paired seeds the smallest possible two-sided exact p is 0.031; with 10 seeds it is 0.002.