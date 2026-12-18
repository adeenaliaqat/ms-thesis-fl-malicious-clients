# Large scale (4 runs)

## Run times and final accuracy (wall time under heavy CPU sharing; not a clean benchmark)
| run                        |   alpha | schedule   |   clients |   rounds |   local_epochs |   samples |   minutes |   final_acc |
|:---------------------------|--------:|:-----------|----------:|---------:|---------------:|----------:|----------:|------------:|
| mnist_a0.1_f0.15_static_s0 |     0.1 | static     |        40 |       40 |              4 |      1500 |      58.8 |       0.977 |
| mnist_a0.1_f0.15_switch_s0 |     0.1 | switch     |        40 |       40 |              4 |      1500 |      58.2 |       0.973 |
| mnist_a100_f0.15_static_s0 |   100   | static     |        40 |       40 |              4 |      1500 |      57.9 |       0.989 |
| mnist_a100_f0.15_switch_s0 |   100   | switch     |        40 |       40 |              4 |      1500 |      58.1 |       0.99  |

## Detector trained on the 20-client grid, tested at 40 clients / 40 rounds
| run                        |   alpha | schedule   |   macro_f1 |   benign_fpr |   attack_recall |   recall_sign |   recall_noise |   recall_labelflip |   recall_stealth |
|:---------------------------|--------:|:-----------|-----------:|-------------:|----------------:|--------------:|---------------:|-------------------:|-----------------:|
| mnist_a0.1_f0.15_static_s0 |     0.1 | static     |      0.835 |        0.054 |           0.971 |             1 |              1 |              0.912 |                1 |
| mnist_a0.1_f0.15_switch_s0 |     0.1 | switch     |      0.802 |        0.067 |           0.971 |             1 |              1 |              0.883 |                1 |
| mnist_a100_f0.15_static_s0 |   100   | static     |      0.816 |        0.062 |           0.975 |             1 |              1 |              0.925 |                1 |
| mnist_a100_f0.15_switch_s0 |   100   | switch     |      0.848 |        0.054 |           0.975 |             1 |              1 |              0.9   |                1 |