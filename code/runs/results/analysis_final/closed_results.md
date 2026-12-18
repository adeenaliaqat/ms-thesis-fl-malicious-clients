# Closed-loop at scale (378 runs)

## alpha = 0.1
| condition   |   n_seeds | accuracy_last5   | targeted_harm   | honest_excluded_or_downweighted   | attackers_caught   |
|:------------|----------:|:-----------------|:----------------|:----------------------------------|:-------------------|
| clean       |        18 | 0.943 ± 0.013    | -               | -                                 | -                  |
| none        |        18 | 0.854 ± 0.063    | 0.191 ± 0.130   | -                                 | -                  |
| median      |        18 | 0.687 ± 0.076    | 0.281 ± 0.187   | -                                 | -                  |
| binary      |        18 | 0.914 ± 0.029    | 0.076 ± 0.076   | 0.067 ± 0.040                     | 0.925 ± 0.021      |
| binary_soft |        18 | 0.910 ± 0.032    | 0.069 ± 0.063   | 0.065 ± 0.040                     | 0.932 ± 0.014      |
| classaware  |        18 | 0.922 ± 0.024    | 0.058 ± 0.059   | 0.117 ± 0.047                     | 0.950 ± 0.018      |
| oracle      |        18 | 0.936 ± 0.015    | 0.020 ± 0.020   | 0.000 ± 0.000                     | 1.000 ± 0.000      |

Attack harm (clean - none) 0.089; oracle gain over none 0.082; oracle gap to clean 0.007.
Paired accuracy classaware minus binary: n=18 seeds, mean +0.0083, wins 15/18, Wilcoxon p=0.0010 (uncorrected)
Paired accuracy classaware minus binary_soft: n=18 seeds, mean +0.0113, wins 16/18, Wilcoxon p=0.0000 (uncorrected)
Paired accuracy binary_soft minus binary: n=18 seeds, mean -0.0031, wins 8/18, Wilcoxon p=0.9323 (uncorrected)
Paired accuracy binary minus none: n=18 seeds, mean +0.0594, wins 18/18, Wilcoxon p=0.0000 (uncorrected)
Paired accuracy classaware minus none: n=18 seeds, mean +0.0677, wins 18/18, Wilcoxon p=0.0000 (uncorrected)

## alpha = 0.5
| condition   |   n_seeds | accuracy_last5   | targeted_harm   | honest_excluded_or_downweighted   | attackers_caught   |
|:------------|----------:|:-----------------|:----------------|:----------------------------------|:-------------------|
| clean       |        18 | 0.971 ± 0.002    | -               | -                                 | -                  |
| none        |        18 | 0.957 ± 0.008    | 0.030 ± 0.017   | -                                 | -                  |
| median      |        18 | 0.949 ± 0.007    | 0.029 ± 0.018   | -                                 | -                  |
| binary      |        18 | 0.968 ± 0.004    | 0.007 ± 0.006   | 0.049 ± 0.028                     | 0.970 ± 0.011      |
| binary_soft |        18 | 0.966 ± 0.004    | 0.010 ± 0.007   | 0.039 ± 0.026                     | 0.974 ± 0.010      |
| classaware  |        18 | 0.968 ± 0.003    | 0.007 ± 0.005   | 0.057 ± 0.027                     | 0.977 ± 0.021      |
| oracle      |        18 | 0.969 ± 0.003    | 0.005 ± 0.003   | 0.000 ± 0.000                     | 1.000 ± 0.000      |

Attack harm (clean - none) 0.014; oracle gain over none 0.012; oracle gap to clean 0.002.
Paired accuracy classaware minus binary: n=18 seeds, mean +0.0006, wins 11/18, Wilcoxon p=0.3812 (uncorrected)
Paired accuracy classaware minus binary_soft: n=18 seeds, mean +0.0019, wins 18/18, Wilcoxon p=0.0000 (uncorrected)
Paired accuracy binary_soft minus binary: n=18 seeds, mean -0.0014, wins 2/18, Wilcoxon p=0.0010 (uncorrected)
Paired accuracy binary minus none: n=18 seeds, mean +0.0107, wins 18/18, Wilcoxon p=0.0000 (uncorrected)
Paired accuracy classaware minus none: n=18 seeds, mean +0.0113, wins 18/18, Wilcoxon p=0.0000 (uncorrected)

## alpha = 100
| condition   |   n_seeds | accuracy_last5   | targeted_harm   | honest_excluded_or_downweighted   | attackers_caught   |
|:------------|----------:|:-----------------|:----------------|:----------------------------------|:-------------------|
| clean       |        18 | 0.977 ± 0.001    | -               | -                                 | -                  |
| none        |        18 | 0.970 ± 0.002    | 0.012 ± 0.004   | -                                 | -                  |
| median      |        18 | 0.968 ± 0.002    | 0.011 ± 0.005   | -                                 | -                  |
| binary      |        18 | 0.976 ± 0.001    | 0.001 ± 0.002   | 0.010 ± 0.011                     | 0.993 ± 0.008      |
| binary_soft |        18 | 0.975 ± 0.001    | 0.003 ± 0.002   | 0.007 ± 0.009                     | 0.994 ± 0.010      |
| classaware  |        18 | 0.975 ± 0.001    | 0.003 ± 0.002   | 0.001 ± 0.002                     | 0.960 ± 0.018      |
| oracle      |        18 | 0.976 ± 0.001    | 0.001 ± 0.002   | 0.000 ± 0.000                     | 1.000 ± 0.000      |

Attack harm (clean - none) 0.007; oracle gain over none 0.005; oracle gap to clean 0.001.
Paired accuracy classaware minus binary: n=18 seeds, mean -0.0003, wins 5/18, Wilcoxon p=0.0191 (uncorrected)
Paired accuracy classaware minus binary_soft: n=18 seeds, mean +0.0008, wins 16/18, Wilcoxon p=0.0005 (uncorrected)
Paired accuracy binary_soft minus binary: n=18 seeds, mean -0.0010, wins 0/18, Wilcoxon p=0.0002 (uncorrected)
Paired accuracy binary minus none: n=18 seeds, mean +0.0052, wins 18/18, Wilcoxon p=0.0000 (uncorrected)
Paired accuracy classaware minus none: n=18 seeds, mean +0.0050, wins 18/18, Wilcoxon p=0.0002 (uncorrected)
