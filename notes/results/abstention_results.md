# Calibrated abstention pilot (RQ3): results

Offline on the 16 open-loop logs (`code/runs/logs/logs2`): 4 seeds x alpha {0.1, 100} x {static, switch}, 4 attack types (sign flip, noise, label flip on held class, colluding stealth pair), 30% attackers. 4 folds: train on 2 seeds, choose the abstention threshold on a 3rd (calibration) seed so that benign false-accusation rate is at most the target, test on the 4th. Reproduce: `python abstention_test.py` in `code/` (under a minute). Full tables: `code/runs/results/abstention_results.md`.

Accusation rule: accused iff predicted class is an attack and its probability >= tau; otherwise not accused.

## Alpha 0.1, single+decayed features
| Target | tau | Honest accused | Attacker recall | Macro-F1 |
|---|---|---|---|---|
| none | 0 | 0.094 ± 0.025 | 0.917 ± 0.036 | 0.889 ± 0.025 |
| 10% | 0.17 | 0.081 ± 0.027 | 0.897 ± 0.055 | 0.885 ± 0.026 |
| 5% | 0.53 | 0.054 ± 0.035 | 0.826 ± 0.110 | 0.864 ± 0.052 |
| 2% | 0.77 | 0.038 ± 0.036 | 0.709 ± 0.135 | 0.816 ± 0.072 |

Alpha 100: honest accused about 0.1% already, threshold chosen 0, nothing to trade.

## Per attack type at the 5% target (alpha 0.1)
Label flip caught 54.6%; sign flip 90.5%; noise 95.0%; stealth pair 95.9%.

## Open set (one type withheld from training, alpha 0.1, 5% target)
| Withheld | Accused as another attack | Routed to unknown | Silently benign |
|---|---|---|---|
| sign | 51% | 49% | 0% |
| noise | 75% | 25% | 0% |
| stealth | 69% | 31% | 0% |
| label flip | 8% | 0% | 92% |

## What it says (honestly)
1. Abstention lets an operator turn a knob: false accusations of honest clients can be roughly halved (9.4% to 5.4%) for about 9 points of recall. This is a normal trade-off curve, not a free improvement.
2. Calibration is approximate: the 2% target was missed (3.8%), fold-to-fold spread is 3-4 points; no guarantee should be claimed.
3. The price is paid by label flipping, the attack that resembles honest skewed clients (caught 55% at the 5% target).
4. The unknown option does not rescue unseen attacks that mimic honest behaviour: a withheld label flip was silently called benign 92% of the time. Outlier-type attacks are at least not silently accepted.
5. This confirms the thesis direction: the hard problem is "bad vs different", and the identifiability limit shows up in three experiments (open loop, closed loop, abstention).

## Caveats
Offline; 4 folds; one calibration seed; RF probabilities not recalibrated (isotonic or Platt is planned); same simulator for train and test; easy stealth attack; no significance tests.

## Next (not run)
Recalibrate probabilities and compare; use more calibration seeds; combine with the change detector (CUSUM) for switching; test on the network benchmark; closed-loop run with the chosen threshold.
