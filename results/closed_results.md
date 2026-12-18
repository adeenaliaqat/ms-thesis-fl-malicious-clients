# Closed-loop pilot (alpha 0.1, 30% attackers, switch after round 10, seeds 10-12)

| condition   |   seeds | final_acc     | mean_last5_acc   | benign_excluded   | attacker_excluded   | attacker_excl_or_downweighted   |
|:------------|--------:|:--------------|:-----------------|:------------------|:--------------------|:--------------------------------|
| clean       |       3 | 0.947 ± 0.005 | 0.943 ± 0.005    | -                 | -                   | -                               |
| none        |       3 | 0.921 ± 0.014 | 0.913 ± 0.016    | -                 | -                   | -                               |
| median      |       3 | 0.810 ± 0.052 | 0.789 ± 0.044    | -                 | -                   | -                               |
| binary      |       3 | 0.940 ± 0.009 | 0.936 ± 0.009    | 0.026 ± 0.022     | 0.733 ± 0.034       | 0.733 ± 0.034                   |
| classaware  |       3 | 0.941 ± 0.008 | 0.936 ± 0.010    | 0.000 ± 0.000     | 0.639 ± 0.039       | 0.731 ± 0.049                   |
| oracle      |       3 | 0.942 ± 0.004 | 0.936 ± 0.005    | 0.000 ± 0.000     | 1.000 ± 0.000       | 1.000 ± 0.000                   |

Mean accuracy over last 5 rounds: clean 0.943, no defence 0.913, harm of the attack = 0.030.