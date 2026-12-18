# Step 1: The core idea (v3, proposed). Nothing in the synopsis is rewritten until you approve this.

## Why change anything
The pilot (Section 3.6 of the v2 synopsis) showed three things about the current idea:
1. Sign flipping and noise are easy to attribute, so "can we label attack types?" is a weak question on its own.
2. The hard, interesting part is **telling an attacker from an honest client with skewed data** (label flipping under strong skew), and what it costs in **benign false positives**.
3. History designs did not simply win; they **trade** macro-F1 for lower benign false positives, and single-round features are a strong baseline.

So the honest centre of gravity is not "a better classifier", it is **when can a server safely name an attack type, and what does acting on it buy**.

## Proposed one-sentence claim
> A server can name a malicious client's attack type from model updates alone only in some regimes. This thesis maps those regimes under non-IID data and behaviour switching, shows how history design and calibrated abstention trade attack recall against benign false positives, and tests whether acting on the attribution improves the global model.

## Problem statement (tight version)
Each round the server must decide, for every client, benign or a named attack type, or abstain. Wrongly accusing an honest client (especially one with unusual data) has a real cost, and no ground truth exists at deployment. Existing work mostly gives a binary label, assumes attackers never change behaviour, or reports different metrics at different heterogeneity levels, so it is unclear when attribution can be trusted.

## Contributions (what you can defend)
1. A reproducible client-level protocol: per-class precision/recall/F1, benign false-positive rate, detection delay, global accuracy, run-level statistics.
2. An **identifiability map**: which attack types are attributable at which heterogeneity level and attack strength, and where they are indistinguishable from honest clients. (Pilot already showed one case.)
3. A controlled study of **history design under switching** (single-round, short, cumulative, decayed) with change detection and a **calibrated unknown/abstain option** that targets a chosen benign false-positive rate.
4. A **utility test**: does attribution-guided, class-aware mitigation beat binary exclusion and robust aggregation, and do findings transfer to a network benchmark?

Not claimed: a new aggregation rule, beating every published defence, detector-aware adaptive attackers, backdoors, secure aggregation.

## Four research questions (replaces the six)
- **RQ1 Identifiability.** Under static attackers, how does attribution quality depend on heterogeneity, attack type and effective attack strength, and where are attacks indistinguishable from honest heterogeneous clients?
- **RQ2 Switching.** How much does attribution degrade after a client switches attack type, and how do single-round, short, cumulative and decayed histories trade macro-F1 against benign false positives and detection delay?
- **RQ3 Calibrated abstention.** Can change detection plus a calibrated unknown option hold the benign false-positive rate near a target while keeping attack recall, including for an attack type withheld from training?
- **RQ4 Utility and transfer.** Does class-aware mitigation give equal or better global accuracy than binary detect-and-exclude and robust aggregation, and does the ranking of methods hold on a network-traffic benchmark?

## Hypotheses (falsifiable)
- **H1.** Attribution quality falls as heterogeneity rises and rises with effective attack strength; label flipping is the class most often confused with benign heterogeneous clients.
- **H2.** Cumulative history loses macro-F1 after a switch; decayed or short windows reduce that loss, with the comparison made along the macro-F1 versus benign-FPR curve, not at one operating point.
- **H3.** Calibrated abstention lowers benign FPR at fixed attack recall relative to no abstention, and routes a withheld attack type to unknown more often than chance.
- **H4.** Under switching and strong heterogeneity, class-aware mitigation gives equal or higher global accuracy than binary exclusion and median aggregation; the method ranking is preserved on the network benchmark.

## Pipeline (unchanged in spirit)
Simulator -> update features (current, short, cumulative, decayed) -> tree-based attributor -> calibration with an abstain threshold set on validation benign rows for a target benign FPR -> change detector (CUSUM) -> class-aware mitigation.
Honest caveat: calibration guarantees assume the calibration data resemble the test data. Under non-IID shift this holds only approximately, so the thesis reports the achieved benign FPR against the target, not a guarantee.

## Scope controls (to keep 12 weeks safe)
- Core: three attacks (sign flip, noise, label flip with a per-attacker source class), MNIST, one network benchmark, three history designs plus single-round baseline, reduced grid sized by timing.
- Stretch: stealthy attack, second network dataset, MUD-HoG code run, backdoor.
- Cut order if time is short: stretch items first, then Fashion-MNIST, then fewer grid cells; never the network experiment.

## Risks to say out loud
1. The attributor is trained offline on simulated attacks, which a real server may not have. Mitigation: unknown class and held-out-attack test.
2. Calibration is approximate under heterogeneity.
3. Novelty is not proven. A narrow arXiv spot check found federated conformal work that protects calibration from malicious clients (e.g. Rob-FCP, ICML 2024), a different problem, but this is not a systematic search; the documented search is still required.
4. Easy attacks can saturate results; the stealthy attack and strong skew are the harder rungs.
5. Pilot is small (5 seeds, reduced scale); it informs design, not conclusions.

## Alternatives I considered
- **Keep v2 as is** (six RQs): safe but diffuse; examiners may see "many small questions".
- **Switching/change-point detection as the only focus:** narrower, more crowded (on-off attack work exists).
- **Identifiability + abstention + utility (proposed):** a clear question, builds on the pilot, and the abstain/FPR angle looks less covered. Moderate risk, moderate payoff.
