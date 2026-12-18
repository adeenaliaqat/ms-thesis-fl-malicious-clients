# Closed-loop at scale (269 runs)

## alpha = 0.1
| condition   |   n_seeds | accuracy_last5   | targeted_harm   | honest_excluded_or_downweighted   | attackers_caught   |
|:------------|----------:|:-----------------|:----------------|:----------------------------------|:-------------------|
| clean       |        13 | 0.944 ± 0.012    | -               | -                                 | -                  |
| none        |        13 | 0.855 ± 0.072    | 0.178 ± 0.147   | -                                 | -                  |
| median      |        13 | 0.697 ± 0.079    | 0.263 ± 0.203   | -                                 | -                  |
| binary      |        13 | 0.922 ± 0.027    | 0.050 ± 0.056   | 0.066 ± 0.043                     | 0.927 ± 0.020      |
| binary_soft |        13 | 0.915 ± 0.034    | 0.051 ± 0.049   | 0.058 ± 0.044                     | 0.932 ± 0.014      |
| classaware  |        13 | 0.927 ± 0.023    | 0.043 ± 0.051   | 0.118 ± 0.052                     | 0.951 ± 0.019      |
| oracle      |        13 | 0.939 ± 0.014    | 0.016 ± 0.013   | 0.000 ± 0.000                     | 1.000 ± 0.000      |

Attack harm (clean - none) 0.089; oracle gain over none 0.083; oracle gap to clean 0.006.
Paired accuracy classaware minus binary: n=13 seeds, mean +0.0051, wins 10/13, Wilcoxon p=0.0327 (uncorrected)
Paired accuracy classaware minus binary_soft: n=13 seeds, mean +0.0118, wins 11/13, Wilcoxon p=0.0012 (uncorrected)
Paired accuracy binary_soft minus binary: n=13 seeds, mean -0.0067, wins 4/13, Wilcoxon p=0.2439 (uncorrected)
Paired accuracy binary minus none: n=13 seeds, mean +0.0665, wins 13/13, Wilcoxon p=0.0002 (uncorrected)
Paired accuracy classaware minus none: n=13 seeds, mean +0.0716, wins 13/13, Wilcoxon p=0.0002 (uncorrected)

## alpha = 0.5
| condition   |   n_seeds | accuracy_last5   | targeted_harm   | honest_excluded_or_downweighted   | attackers_caught   |
|:------------|----------:|:-----------------|:----------------|:----------------------------------|:-------------------|
| clean       |        13 | 0.971 ± 0.002    | -               | -                                 | -                  |
| none        |        13 | 0.957 ± 0.009    | 0.032 ± 0.018   | -                                 | -                  |
| median      |        13 | 0.949 ± 0.007    | 0.033 ± 0.019   | -                                 | -                  |
| binary      |        13 | 0.968 ± 0.004    | 0.009 ± 0.006   | 0.041 ± 0.012                     | 0.969 ± 0.013      |
| binary_soft |        13 | 0.966 ± 0.004    | 0.011 ± 0.008   | 0.031 ± 0.011                     | 0.974 ± 0.011      |
| classaware  |        13 | 0.968 ± 0.003    | 0.008 ± 0.005   | 0.045 ± 0.015                     | 0.974 ± 0.023      |
| oracle      |        13 | 0.969 ± 0.003    | 0.006 ± 0.003   | 0.000 ± 0.000                     | 1.000 ± 0.000      |

Attack harm (clean - none) 0.014; oracle gain over none 0.012; oracle gap to clean 0.002.
Paired accuracy classaware minus binary: n=13 seeds, mean +0.0005, wins 7/13, Wilcoxon p=0.7910 (uncorrected)
Paired accuracy classaware minus binary_soft: n=13 seeds, mean +0.0018, wins 13/13, Wilcoxon p=0.0002 (uncorrected)
Paired accuracy binary_soft minus binary: n=13 seeds, mean -0.0013, wins 1/13, Wilcoxon p=0.0134 (uncorrected)
Paired accuracy binary minus none: n=13 seeds, mean +0.0110, wins 13/13, Wilcoxon p=0.0002 (uncorrected)
Paired accuracy classaware minus none: n=13 seeds, mean +0.0115, wins 13/13, Wilcoxon p=0.0002 (uncorrected)

## alpha = 100
| condition   |   n_seeds | accuracy_last5   | targeted_harm   | honest_excluded_or_downweighted   | attackers_caught   |
|:------------|----------:|:-----------------|:----------------|:----------------------------------|:-------------------|
| clean       |        13 | 0.977 ± 0.001    | -               | -                                 | -                  |
| none        |        13 | 0.970 ± 0.002    | 0.012 ± 0.004   | -                                 | -                  |
| median      |        13 | 0.968 ± 0.002    | 0.011 ± 0.004   | -                                 | -                  |
| binary      |        12 | 0.976 ± 0.001    | 0.001 ± 0.002   | 0.011 ± 0.012                     | 0.995 ± 0.004      |
| binary_soft |        12 | 0.975 ± 0.001    | 0.004 ± 0.002   | 0.006 ± 0.009                     | 0.997 ± 0.004      |
| classaware  |        12 | 0.975 ± 0.001    | 0.003 ± 0.002   | 0.001 ± 0.002                     | 0.962 ± 0.014      |
| oracle      |        12 | 0.976 ± 0.001    | 0.001 ± 0.002   | 0.000 ± 0.000                     | 1.000 ± 0.000      |

Attack harm (clean - none) 0.007; oracle gain over none 0.005; oracle gap to clean 0.001.
Paired accuracy classaware minus binary: n=12 seeds, mean -0.0003, wins 4/12, Wilcoxon p=0.0537 (uncorrected)
Paired accuracy classaware minus binary_soft: n=12 seeds, mean +0.0009, wins 11/12, Wilcoxon p=0.0010 (uncorrected)
Paired accuracy binary_soft minus binary: n=12 seeds, mean -0.0011, wins 0/12, Wilcoxon p=0.0005 (uncorrected)
Paired accuracy binary minus none: n=12 seeds, mean +0.0053, wins 12/12, Wilcoxon p=0.0005 (uncorrected)
Paired accuracy classaware minus none: n=12 seeds, mean +0.0050, wins 12/12, Wilcoxon p=0.0005 (uncorrected)
