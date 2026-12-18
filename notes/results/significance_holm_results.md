# Fashion-MNIST transfer: peer features vs base (per-seed means, 10 seeds, Wilcoxon, Holm over 9 tests)

| alpha | metric | mean difference (peers - base) | seeds improved | p | Holm p |
|---|---|---|---|---|---|
| 0.1 | fpr | -0.0332 | 9/10 | 0.0039 | 0.0352 |
| 0.1 | macro_f1 | +0.0204 | 8/10 | 0.0273 | 0.2188 |
| 0.1 | lf | +0.0100 | 6/10 | 0.8457 | 1.0000 |
| 0.5 | fpr | -0.0035 | 5/10 | 0.8438 | 1.0000 |
| 0.5 | macro_f1 | +0.0043 | 6/10 | 0.5566 | 1.0000 |
| 0.5 | lf | -0.0064 | 5/10 | 0.7695 | 1.0000 |
| 100.0 | fpr | +0.0000 | 0/10 | 1.0000 | 1.0000 |
| 100.0 | macro_f1 | -0.0027 | 6/10 | 0.7422 | 1.0000 |
| 100.0 | lf | -0.0036 | 6/10 | 0.5234 | 1.0000 |

# Holm correction over the study's key claims (reported p-values; '< 0.001' entered as 0.001, so adjusted values are conservative)

| claim | reported p | Holm-adjusted p | significant at 0.05 |
|---|---|---|---|
| Class-aware vs hard binary, alpha 0.1 (15/18 seeds) | 0.001 | 0.0100 | yes |
| Class-aware vs soft binary, alpha 0.1 | 0.001 | 0.0100 | yes |
| Soft vs hard binary, alpha 0.1 | 0.93 | 0.9300 | no |
| Class-aware vs binary, alpha 100 (class-aware worse) | 0.019 | 0.0570 | no |
| Persistence k=2/3 lowers recall | 0.001 | 0.0100 | yes |
| Single+decayed vs single-round, macro-F1 | 0.0009 | 0.0099 | yes |
| Single+decayed vs single-round, false accusations | 0.001 | 0.0100 | yes |
| Decayed alone vs single-round (worse) | 0.001 | 0.0100 | yes |
| Peer features macro-F1 alpha 0.1 (MNIST CV) | 0.0018 | 0.0100 | yes |
| Peer features macro-F1 alpha 0.5 (MNIST CV) | 0.0085 | 0.0340 | yes |
| Peer features label-flip recall alpha 0.1 (MNIST CV) | 0.0799 | 0.1598 | no |