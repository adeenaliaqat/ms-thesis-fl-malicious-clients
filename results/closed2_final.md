# Experiment 2 final (4 seeds per cell; 30% attackers incl. colluding stealth pair; label flip on held class; switch after round 10)

## alpha = 0.1
| condition   |   n | accuracy_last5   | targeted_harm   | honest_excluded   | honest_excl_or_downweighted   | attackers_caught   |
|:------------|----:|:-----------------|:----------------|:------------------|:------------------------------|:-------------------|
| clean       |   4 | 0.945 ± 0.006    | -               | -                 | -                             | -                  |
| none        |   4 | 0.865 ± 0.030    | 0.088 ± 0.020   | -                 | -                             | -                  |
| median      |   4 | 0.607 ± 0.035    | 0.254 ± 0.172   | -                 | -                             | -                  |
| binary      |   4 | 0.904 ± 0.039    | 0.040 ± 0.013   | 0.125 ± 0.069     | 0.125 ± 0.069                 | 0.908 ± 0.053      |
| binary_soft |   4 | 0.912 ± 0.026    | 0.022 ± 0.012   | 0.000 ± 0.000     | 0.119 ± 0.071                 | 0.913 ± 0.046      |
| classaware  |   4 | 0.923 ± 0.018    | 0.019 ± 0.009   | 0.007 ± 0.004     | 0.141 ± 0.075                 | 0.929 ± 0.029      |
| oracle      |   4 | 0.936 ± 0.005    | 0.008 ± 0.010   | 0.000 ± 0.000     | 0.000 ± 0.000                 | 1.000 ± 0.000      |

Attack harm (clean-none) 0.080; oracle gain over none 0.071; oracle gap to clean 0.009.
Paired accuracy classaware minus binary per seed: [0.055, 0.006, 0.003, 0.013] mean +0.019
Paired accuracy classaware minus binary_soft per seed: [0.025, 0.007, 0.004, 0.009] mean +0.011
Paired accuracy binary_soft minus binary per seed: [0.03, -0.001, -0.001, 0.004] mean +0.008
binary_soft attacker rounds caught by true type: sign 1.00, noise 1.00, labelflip 0.65, stealth 1.00
classaware attacker rounds caught by true type: sign 0.97, noise 1.00, labelflip 0.74, stealth 1.00

## alpha = 100
| condition   |   n | accuracy_last5   | targeted_harm   | honest_excluded   | honest_excl_or_downweighted   | attackers_caught   |
|:------------|----:|:-----------------|:----------------|:------------------|:------------------------------|:-------------------|
| clean       |   4 | 0.976 ± 0.001    | -               | -                 | -                             | -                  |
| none        |   4 | 0.969 ± 0.003    | 0.014 ± 0.003   | -                 | -                             | -                  |
| median      |   4 | 0.967 ± 0.002    | 0.013 ± 0.003   | -                 | -                             | -                  |
| binary      |   4 | 0.975 ± 0.002    | 0.002 ± 0.001   | 0.018 ± 0.006     | 0.018 ± 0.006                 | 0.998 ± 0.004      |
| binary_soft |   4 | 0.973 ± 0.002    | 0.004 ± 0.002   | 0.000 ± 0.000     | 0.009 ± 0.006                 | 0.998 ± 0.004      |
| classaware  |   4 | 0.974 ± 0.002    | 0.003 ± 0.002   | 0.004 ± 0.004     | 0.004 ± 0.003                 | 0.960 ± 0.020      |
| oracle      |   4 | 0.975 ± 0.002    | 0.002 ± 0.001   | 0.000 ± 0.000     | 0.000 ± 0.000                 | 1.000 ± 0.000      |

Attack harm (clean-none) 0.008; oracle gain over none 0.006; oracle gap to clean 0.002.
Paired accuracy classaware minus binary per seed: [-0.001, -0.001, -0.001, -0.0] mean -0.000
Paired accuracy classaware minus binary_soft per seed: [0.001, 0.001, 0.001, 0.001] mean +0.001
Paired accuracy binary_soft minus binary per seed: [-0.001, -0.001, -0.002, -0.001] mean -0.001
binary_soft attacker rounds caught by true type: sign 0.99, noise 1.00, labelflip 1.00, stealth 1.00
classaware attacker rounds caught by true type: sign 0.84, noise 1.00, labelflip 1.00, stealth 1.00
