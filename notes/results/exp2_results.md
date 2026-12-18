# Experiment 2 results (closed loop, harder attacks, soft-binary control)

Full tables: `results/closed2_final.md`. Reproduce with `src/run_closed_loop_pilot2.ps1`, then `closed_loop_pilot2_final.py` (about 1 h 20 min on this laptop with all runs in parallel).

Setup: MNIST, 20 clients, 20 rounds, 30% attackers (6 of 20) that all change type after round 10. Attacks: sign flip, noise, label flip on the class the attacker holds most, and a colluding stealth pair (honest mean shifted by 1 std against its sign). Five-class attributor retrained on 16 open-loop logs (seeds 0-3); closed-loop seeds 10-13; 4 seeds; alpha 0.1 and 100.

## Headline at alpha 0.1 (strong skew)
| Condition | Accuracy (last 5 rounds) | Targeted harm | Honest excluded or down-weighted | Attacker rounds caught |
|---|---|---|---|---|
| Clean | 0.945 | n/a | n/a | n/a |
| No defence | 0.865 | 0.088 | n/a | n/a |
| Median | 0.607 | 0.254 | n/a | n/a |
| Binary (hard exclude) | 0.904 | 0.040 | 12.5% | 90.8% |
| Binary (soft, weight 0.25) | 0.912 | 0.022 | 11.9% | 91.3% |
| Class-aware | 0.923 | 0.019 | 14.1% | 92.9% |
| Oracle | 0.936 | 0.008 | 0% | 100% |

At alpha 100 the attack cost under one point and all defences were within 0.002 of each other: no information.

## What it says
1. **Stronger attacks create headroom under strong skew** (0.945 to 0.865; oracle 0.936).
2. **Class-aware is best but only modestly.** +0.019 over hard binary (4/4 seeds positive), +0.011 over the soft control (4/4 positive). Small compared with the seed spread; not significance-tested.
3. **About half of the gain over hard exclusion is simply a graded response** (soft binary +0.008). Most of the targeted-harm reduction also comes from soft handling (0.040 to 0.022), with naming the attack adding little (0.022 to 0.019).
4. **The "bad vs different" problem is real**: every detector flagged 12-14% of honest client-rounds at alpha 0.1 (under 2% at alpha 100) and caught only 65-74% of label-flip rounds. This is the strongest, most thesis-relevant result.
5. **My earlier "class-aware excludes 0% of honest clients" was a metric error** (it ignored down-weighting). Corrected: class-aware affects slightly more honest clients (14.1%) than hard binary (12.5%).
6. **Median aggregation collapses** under strong skew (0.607).

## Honest verdict on the idea
- "Naming the attack improves the global model" is **weakly supported at best** (about 1 point beyond a soft response, 4 seeds, not tested).
- What the data do support: graded response beats hard exclusion under heterogeneity; honest-but-different clients are the main error source; labels flipping is hardest to catch. That points the thesis at **identifiability and false-accusation control (RQ1, RQ3)** as the core, with mitigation as a secondary, honestly reported experiment.

## Caveats
4 seeds; reduced scale; one schedule; stealth colluders submit identical vectors (easy to detect); attributor trained and tested in the same simulator; no significance tests; the first closed-loop pilot did not record honest down-weighting.

## Suggested next experiments (not run)
Abstention thresholds to lower the 12-14% honest flags (RQ3); stealth variant with independent perturbations; more seeds and a significance test; a heterogeneity level between 0.1 and 100 (for example 0.5); the network benchmark.
