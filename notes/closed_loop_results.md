# Closed-loop pilot: results and what they mean

Setup: MNIST, 20 clients, 20 rounds, Dirichlet alpha 0.1, 30% attackers (6 of 20) switching after round 10, seeds 10-12 (not used to train the attributor). The attributor was trained on the earlier open-loop pilot logs (20% attackers), so there is a deliberate distribution shift. Accuracy is the mean test accuracy over the last 5 rounds.

| Condition | Accuracy (mean ± std, 3 seeds) | Honest clients wrongly excluded | Attacker rounds excluded |
|---|---|---|---|
| Clean (no attackers) | 0.943 ± 0.005 | n/a | n/a |
| No defence (FedAvg) | 0.913 ± 0.016 | n/a | n/a |
| Coordinate-wise median | 0.789 ± 0.044 | n/a | n/a |
| Binary detect-and-exclude | 0.936 ± 0.009 | 2.6% | 73% |
| Class-aware mitigation | 0.936 ± 0.010 | 0.0% | 64% excluded, 73% excluded or down-weighted |
| Oracle (excludes true attackers) | 0.936 ± 0.005 | 0.0% | 100% |

## What the results say (honestly)
1. **The attack harms little at this scale.** Clean 0.943 vs no defence 0.913: a 3-point gap. Accuracy is a weak measure of harm here.
2. **Headroom is tiny.** Even the oracle only reaches 0.936, below clean, because excluding attackers also throws away their data. So the most any defence can gain over no defence is about 2.3 points, which is the same size as the seed-to-seed noise (std about 0.01).
3. **Detect-and-exclude works.** Both binary and class-aware match the oracle (0.936). Our features and classifier catch enough attackers to recover essentially all the achievable accuracy, even with a 20%-to-30% distribution shift.
4. **Naming the attack gave no accuracy benefit over binary.** 0.936 vs 0.936; per-seed values differ by at most 0.001. This is the key negative finding: the claim "attribution-guided mitigation improves global accuracy" is **not supported** by this pilot.
5. **One small difference in class-aware's favour:** 0% honest clients excluded vs 2.6% for binary. With 3 seeds this could be chance; it needs more runs before being claimed.
6. **Median aggregation is the worst (0.789)**, far below no defence, under strong label skew. Honest clients' updates differ a lot, so the median discards useful information. This matches the literature note that robust aggregators can underperform FedAvg, and it is a useful baseline result.
7. **About 27 to 36% of attacker rounds are missed.** Some of that is rounds right after a switch and label-flip rounds that changed few or no labels (ineffective attacks), not necessarily failures.

## Caveats
3 seeds, reduced scale, one heterogeneity level, one switching schedule, no significance tests, attributor trained on different attacker share, label flip uses a fixed source class (many rounds ineffective at alpha 0.1). Treat as a feasibility check, not a conclusion.

## So is the idea dead?
No, but one pillar needs to change. The part that held up: the identifiability and switching findings from the open-loop pilot (cumulative history lags, single-round is strong, label-flip rounds can be ineffective, history trades F1 for benign FPR). The part that did not: "naming the attack improves the global model's accuracy".

## Rethink (recommended, applied as synopsis v4)
- Keep the core: **"bad versus different"**: when can a server tell an attacker from an honest heterogeneous client, name the attack, and control false accusations, including after a behaviour switch.
- **Do not claim an accuracy benefit from attribution.** Justify attribution by what accuracy does not capture: (a) false exclusions of honest clients, (b) **targeted harm** (label flipping damages specific classes while global accuracy hides it), (c) the operator's ability to respond differently (exclude vs audit).
- Reword H4 as **non-inferiority on accuracy** plus **fewer false exclusions** and **lower targeted harm**, and say the pilot found no accuracy difference.
- Add **per-class (attacked-class) accuracy** to the utility metrics, because global accuracy is too coarse.
- Treat harm headroom as a design issue: use stronger or stealthier attacks (the stealth attack moves from stretch toward core if the supervisor agrees) and more heterogeneity levels so that there is room for defences to differ.
- Report median aggregation honestly as a weak baseline under strong skew.

## Next experiments (not yet run)
1. Same closed-loop test with a per-class accuracy metric and label-flip attackers whose source class they actually hold, 5+ seeds, alpha 0.1 and 100.
2. A stronger attack setting (stealthy, or scaled updates) to create headroom.
3. Retrain the attributor on 30% attacker logs to remove the distribution-shift confound.
4. Check whether 0% vs 2.6% false exclusions survives more seeds.
