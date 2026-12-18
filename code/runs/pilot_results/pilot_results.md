# Pilot results (leave-one-seed-out, 5 seeds)

## Macro-F1 and benign FPR by design
|   alpha | segment                     | design           | macro_f1      | benign_fpr    |
|--------:|:----------------------------|:-----------------|:--------------|:--------------|
|     0.1 | static (all rounds)         | B1 single-round  | 0.765 ± 0.038 | 0.079 ± 0.019 |
|     0.1 | static (all rounds)         | short window (3) | 0.747 ± 0.040 | 0.069 ± 0.023 |
|     0.1 | static (all rounds)         | B2 cumulative    | 0.715 ± 0.066 | 0.041 ± 0.028 |
|     0.1 | static (all rounds)         | P decayed (0.7)  | 0.733 ± 0.044 | 0.057 ± 0.025 |
|     0.1 | switch: before (r<=10)      | B1 single-round  | 0.757 ± 0.046 | 0.068 ± 0.030 |
|     0.1 | switch: before (r<=10)      | short window (3) | 0.765 ± 0.059 | 0.046 ± 0.025 |
|     0.1 | switch: before (r<=10)      | B2 cumulative    | 0.734 ± 0.061 | 0.040 ± 0.023 |
|     0.1 | switch: before (r<=10)      | P decayed (0.7)  | 0.753 ± 0.045 | 0.046 ± 0.025 |
|     0.1 | switch: just after (r11-15) | B1 single-round  | 0.828 ± 0.070 | 0.100 ± 0.044 |
|     0.1 | switch: just after (r11-15) | short window (3) | 0.766 ± 0.033 | 0.083 ± 0.057 |
|     0.1 | switch: just after (r11-15) | B2 cumulative    | 0.661 ± 0.164 | 0.040 ± 0.054 |
|     0.1 | switch: just after (r11-15) | P decayed (0.7)  | 0.711 ± 0.027 | 0.060 ± 0.055 |
|     0.1 | switch: later (r16-20)      | B1 single-round  | 0.848 ± 0.051 | 0.105 ± 0.029 |
|     0.1 | switch: later (r16-20)      | short window (3) | 0.835 ± 0.063 | 0.115 ± 0.046 |
|     0.1 | switch: later (r16-20)      | B2 cumulative    | 0.796 ± 0.139 | 0.030 ± 0.032 |
|     0.1 | switch: later (r16-20)      | P decayed (0.7)  | 0.866 ± 0.065 | 0.090 ± 0.046 |
|   100   | static (all rounds)         | B1 single-round  | 0.985 ± 0.012 | 0.004 ± 0.004 |
|   100   | static (all rounds)         | short window (3) | 0.992 ± 0.011 | 0.003 ± 0.003 |
|   100   | static (all rounds)         | B2 cumulative    | 0.977 ± 0.037 | 0.004 ± 0.006 |
|   100   | static (all rounds)         | P decayed (0.7)  | 0.992 ± 0.012 | 0.003 ± 0.005 |
|   100   | switch: before (r<=10)      | B1 single-round  | 0.975 ± 0.020 | 0.005 ± 0.006 |
|   100   | switch: before (r<=10)      | short window (3) | 0.989 ± 0.013 | 0.003 ± 0.005 |
|   100   | switch: before (r<=10)      | B2 cumulative    | 0.986 ± 0.012 | 0.003 ± 0.005 |
|   100   | switch: before (r<=10)      | P decayed (0.7)  | 0.995 ± 0.007 | 0.001 ± 0.003 |
|   100   | switch: just after (r11-15) | B1 single-round  | 0.987 ± 0.016 | 0.003 ± 0.005 |
|   100   | switch: just after (r11-15) | short window (3) | 0.927 ± 0.024 | 0.000 ± 0.000 |
|   100   | switch: just after (r11-15) | B2 cumulative    | 0.883 ± 0.044 | 0.000 ± 0.000 |
|   100   | switch: just after (r11-15) | P decayed (0.7)  | 0.902 ± 0.023 | 0.000 ± 0.000 |
|   100   | switch: later (r16-20)      | B1 single-round  | 1.000 ± 0.000 | 0.000 ± 0.000 |
|   100   | switch: later (r16-20)      | short window (3) | 1.000 ± 0.000 | 0.000 ± 0.000 |
|   100   | switch: later (r16-20)      | B2 cumulative    | 0.990 ± 0.020 | 0.007 ± 0.015 |
|   100   | switch: later (r16-20)      | P decayed (0.7)  | 0.996 ± 0.007 | 0.003 ± 0.005 |

## Detection delay after switch
|   alpha | design           |   attackers | never_recovered   |   median_delay_rounds |
|--------:|:-----------------|------------:|:------------------|----------------------:|
|     0.1 | B1 single-round  |          20 | 1/20              |                     0 |
|     0.1 | short window (3) |          20 | 1/20              |                     1 |
|     0.1 | B2 cumulative    |          20 | 3/20              |                     1 |
|     0.1 | P decayed (0.7)  |          20 | 1/20              |                     1 |
|   100   | B1 single-round  |          20 | 0/20              |                     0 |
|   100   | short window (3) |          20 | 0/20              |                     0 |
|   100   | B2 cumulative    |          20 | 0/20              |                     1 |
|   100   | P decayed (0.7)  |          20 | 0/20              |                     0 |

## Label-flip effectiveness
|   alpha | schedule   |   lf_client_rounds |   zero_effect |   mean_flipped |
|--------:|:-----------|-------------------:|--------------:|---------------:|
|     0.1 | static     |                100 |         0.8   |          0.4   |
|     0.1 | switch     |                110 |         0.455 |         72.364 |
|   100   | static     |                100 |         0     |         62.2   |
|   100   | switch     |                110 |         0     |         60.636 |

## Global accuracy at last round (no defence)
|   alpha | schedule   |   mean |   std |
|--------:|:-----------|-------:|------:|
|     0.1 | static     |  0.932 | 0.022 |
|     0.1 | switch     |  0.947 | 0.009 |
|   100   | static     |  0.974 | 0.001 |
|   100   | switch     |  0.977 | 0.001 |
