# Closed-loop experiment 2 (30% attackers incl. stealth, label-flip on held class, switch after round 10)

## Dirichlet alpha = 0.1
| condition   |   seeds | accuracy_last5   | targeted_harm   | honest_excluded   | attackers_excl_or_down   |
|:------------|--------:|:-----------------|:----------------|:------------------|:-------------------------|
| clean       |       2 | 0.943 ± 0.006    | -               | -                 | -                        |
| none        |       2 | 0.845 ± 0.001    | 0.086 ± 0.002   | -                 | -                        |
| median      |       2 | 0.587 ± 0.031    | 0.126 ± 0.075   | -                 | -                        |
| binary      |       2 | 0.884 ± 0.045    | 0.047 ± 0.008   | 0.120 ± 0.084     | 0.875 ± 0.058            |
| classaware  |       2 | 0.914 ± 0.021    | 0.012 ± 0.002   | 0.009 ± 0.002     | 0.917 ± 0.033            |
| oracle      |       2 | 0.933 ± 0.004    | -0.001 ± 0.003  | 0.000 ± 0.000     | 1.000 ± 0.000            |

targeted_harm = recall on the attacked (label-flip source) classes in the clean run minus recall in this condition, last 5 rounds; larger is worse.

Attack harm (clean - none) = 0.098; oracle gain over none = 0.088; oracle gap to clean = 0.010.
Paired class-aware minus binary accuracy per seed: [np.float64(0.055), np.float64(0.006)] (mean +0.030).
Paired honest-exclusion reduction (binary minus class-aware) per seed: [np.float64(0.196), np.float64(0.025)] (mean +0.111).
binary: share of attacker rounds excluded or down-weighted by true type: sign_flip 1.00 (n=60), noise 1.00 (n=40), label_flip 0.50 (n=60), stealth 1.00 (n=80)
classaware: share of attacker rounds excluded or down-weighted by true type: sign_flip 0.98 (n=60), noise 1.00 (n=40), label_flip 0.68 (n=60), stealth 1.00 (n=80)

## Dirichlet alpha = 100
| condition   |   seeds | accuracy_last5   | targeted_harm   | honest_excluded   | attackers_excl_or_down   |
|:------------|--------:|:-----------------|:----------------|:------------------|:-------------------------|
| clean       |       2 | 0.977 ± 0.001    | -               | -                 | -                        |
| none        |       2 | 0.970 ± 0.003    | 0.014 ± 0.002   | -                 | -                        |
| median      |       2 | 0.968 ± 0.003    | 0.014 ± 0.003   | -                 | -                        |
| binary      |       2 | 0.976 ± 0.002    | 0.002 ± 0.002   | 0.023 ± 0.002     | 0.996 ± 0.004            |
| classaware  |       2 | 0.975 ± 0.002    | 0.003 ± 0.002   | 0.007 ± 0.000     | 0.942 ± 0.008            |
| oracle      |       2 | 0.976 ± 0.002    | 0.002 ± 0.001   | 0.000 ± 0.000     | 1.000 ± 0.000            |

targeted_harm = recall on the attacked (label-flip source) classes in the clean run minus recall in this condition, last 5 rounds; larger is worse.

Attack harm (clean - none) = 0.007; oracle gain over none = 0.006; oracle gap to clean = 0.001.
Paired class-aware minus binary accuracy per seed: [np.float64(-0.001), np.float64(-0.001)] (mean -0.001).
Paired honest-exclusion reduction (binary minus class-aware) per seed: [np.float64(0.018), np.float64(0.014)] (mean +0.016).
binary: share of attacker rounds excluded or down-weighted by true type: sign_flip 0.98 (n=60), noise 1.00 (n=40), label_flip 1.00 (n=60), stealth 1.00 (n=80)
classaware: share of attacker rounds excluded or down-weighted by true type: sign_flip 0.77 (n=60), noise 1.00 (n=40), label_flip 1.00 (n=60), stealth 1.00 (n=80)
