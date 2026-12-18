# Leave-one-attack-type-out (detector never saw the held-out type in training; grouped 5-fold CV by seed, MNIST grid)

flagged_as_attack: predicted as ANY attack class; called_benign: missed; _06/_08: also counts 'unknown' when top probability < 0.6 / 0.8 (with the benign false-flag rate under the same rule).

|                       |   flagged_as_attack |   called_benign |   flagged_or_unknown_06 |   benign_fpr_06 |   flagged_or_unknown_08 |   benign_fpr_08 |   benign_fpr |
|:----------------------|--------------------:|----------------:|------------------------:|----------------:|------------------------:|----------------:|-------------:|
| ('label flip', 0.1)   |               0.077 |           0.923 |                   0.141 |           0.001 |                   0.201 |           0.002 |        0     |
| ('label flip', 0.5)   |               0.063 |           0.937 |                   0.125 |           0     |                   0.207 |           0.001 |        0     |
| ('label flip', 100.0) |               0.052 |           0.948 |                   0.107 |           0     |                   0.158 |           0     |        0     |
| ('noise', 0.1)        |               0.967 |           0.033 |                   0.994 |           0.05  |                   1     |           0.128 |        0.033 |
| ('noise', 0.5)        |               0.967 |           0.033 |                   0.998 |           0.015 |                   1     |           0.041 |        0.008 |
| ('noise', 100.0)      |               0.72  |           0.28  |                   0.978 |           0     |                   1     |           0.001 |        0     |
| ('sign flip', 0.1)    |               0.998 |           0.002 |                   1     |           0.053 |                   1     |           0.131 |        0.034 |
| ('sign flip', 0.5)    |               0.975 |           0.025 |                   0.994 |           0.015 |                   0.999 |           0.039 |        0.009 |
| ('sign flip', 100.0)  |               0.927 |           0.073 |                   0.969 |           0     |                   0.993 |           0.001 |        0     |
| ('stealth', 0.1)      |               1     |           0     |                   1     |           0.053 |                   1     |           0.132 |        0.034 |
| ('stealth', 0.5)      |               0.978 |           0.022 |                   1     |           0.015 |                   1     |           0.042 |        0.009 |
| ('stealth', 100.0)    |               0.9   |           0.1   |                   0.9   |           0     |                   0.902 |           0.001 |        0     |