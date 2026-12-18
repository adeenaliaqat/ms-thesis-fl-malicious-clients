# Thesis study guide: what you must be able to explain

How to use this: read a section, close it, explain it aloud in your own words, then check. If you cannot explain a number or a method, do not say it in the room. Numbers come from `notes/results/overnight_results.md`, `notes/*_results.md` and the synopsis (v9).

---
## 1. The idea in 60 seconds
Federated learning (FL) trains one shared model across many clients without sharing their data. The server only sees each client's model update. A malicious client can poison the shared model by sending a bad update. Most defences answer "is this client bad?" (yes/no) or just reduce the damage. This thesis asks something harder: **can the server say which kind of attack a client is doing, from the updates alone, and what does it cost when honest clients with unusual data are wrongly accused?** The core tension is "bad versus different": an honest client with skewed data looks different, not bad.

## 2. Basic concepts (know each in two sentences)
- **Federated learning / FedAvg:** clients train locally, the server averages their updates into a global model each round.
- **Model update:** the change in model weights after local training. Here a vector of 18,378 numbers (tiny CNN).
- **Poisoning:** data poisoning (e.g. flipping labels) or model poisoning (sending a crafted update).
- **Non-IID data and Dirichlet alpha:** clients hold different class mixes. Alpha controls it: 0.1 = very skewed, 0.5 = moderate, 100 = nearly identical clients.
- **Attack types in this study:** sign flip (negate the update), additive noise (add Gaussian noise), label flip (relabel a class as another before training), stealth (two colluding clients submit updates close to the honest mean but nudged against it).
- **Attack schedules:** static, switch (changes attack after round 10), alternate (changes every 5 rounds).
- **Robust aggregation (Krum, median, trimmed mean):** reduce the influence of outliers; they tolerate attackers but do not name them.
- **Features (computed by the server per client per round):** cosine similarity to the median update, to the client's own previous update, norm ratio, sign agreement, output-layer similarity and row size. Plus an exponentially decayed history (EMA, factor 0.3) of each.
- **Random forest:** many decision trees voting; here it maps the 12 features to one of 5 classes (benign, sign flip, noise, label flip, stealth).
- **Abstention ("unknown"):** if the top class probability is below a threshold, the detector says "uncertain" and does not accuse. The threshold is chosen on calibration runs to hit a target false-accusation rate.
- **Persistence rule:** accuse only after being flagged in k consecutive rounds.
- **Metrics:** per-class precision and recall; macro-F1 (average F1 over classes present); benign false-accusation (false positive) rate; detection delay; global accuracy.
- **Statistics:** paired Wilcoxon signed-rank test over seeds; Holm correction when many tests are run (controls the chance of false discoveries).
- **Level 1 detector:** a research prototype. It flags and reports for human review; it never blocks a client automatically.

## 3. Why this problem, and why not just crypto?
Hashing, signatures and encryption prove who sent an update and that it was not altered in transit. A properly signed update can still be poisoned, so cryptography does not solve poisoning. Secure aggregation hides individual updates, which makes inspecting them harder. So the gap is behavioural: judging the content of valid updates. Why deep/machine learning: attack patterns are many and subtle; a learned classifier combines several weak signals better than a hand rule.

## 4. Research questions and hypotheses
- RQ1 identifiability: how well can attack type be told from updates, and where is it indistinguishable from heterogeneous honest clients? (H1: quality falls as heterogeneity rises; label flip is most confused with benign.)
- RQ2 switching: how much does attribution degrade after a client switches attack, and does decayed history help? (H2.)
- RQ3 calibrated abstention: can a threshold control false accusations at a cost in recall? (H3.)
- RQ4 transfer: do the findings hold on a network-traffic benchmark? (H4; **not run yet**.)
- Exploratory (no hypothesis): does acting on the attack type improve the global model?

## 5. What was actually done (the work, in order)
1. **Simulator:** 20 clients, small CNN (18,378 parameters), MNIST and Fashion-MNIST, Dirichlet label skew, 20 rounds, 2 local epochs, 600 samples per client. About 5 CPU-minutes per run.
2. **Attacks and unit checks:** four attack types, three schedules, checked by scripts.
3. **Pilots:** open-loop pilot (20 runs), closed-loop with weak attacks (18), stronger attacks with a soft-binary control (64), calibrated abstention (offline), cost check.
4. **Large study:** 1,006 unattended runs in about 12 hours on a laptop: closed loop (378 runs, 18 seeds), full MNIST grid (405 runs, 15 seeds, 3 alphas x 3 attacker shares x 3 schedules), Fashion-MNIST (90), attack-strength sweep (72), samples per client (32), federation size (24), large scale (4).
5. **Offline follow-ups on saved raw updates:** peer-similarity features, Holm-corrected tests, held-out attack types, the 40-client diagnosis, a prototype audit tool.
6. **Literature search and verification** (24 query strings, 58 references).

**Fair evaluation design:** leave-one-seed-out or grouped cross-validation by seed so no seed appears in both training and testing; calibration seeds separate from test seeds.

## 6. Results you must know (and their honest size)
- **Heterogeneity dominates.** Macro-F1 0.88 to 0.93 at alpha 0.1, 0.96 to 0.98 at 0.5, 0.99 to 1.0 at 100.
- **False accusations at strong skew:** about 2 to 6% of honest client-rounds rise with attacker share (2.3, 3.3, 6.0%); label-flip recall falls (0.86, 0.73, 0.53) as attackers go from 10% to 30%.
- **History:** single-round plus decayed features beat single-round (+0.016 macro-F1, 13/15 seeds; false accusations -0.027, 15/15). Decayed alone is worse (-0.055). Cumulative history lags after a switch.
- **Persistence k=2/3** lowers recall by 0.112/0.222 (p < 0.001).
- **Abstention:** halves false accusations at a cost in recall that falls mainly on label flipping; the target is met in only 60 to 67% of folds (80% with a conservative target).
- **Mitigation (exploratory):** class-aware beats hard binary by only +0.008 accuracy at alpha 0.1 (15/18 seeds); soft binary is no better than hard (p = 0.93); near-IID, attacks cost almost nothing.
- **Transfer:** a detector trained at one skew or strength does not transfer well (trained near-IID, tested at strong skew: 52% of honest clients accused); Fashion-MNIST in-domain macro-F1 0.861.
- **Peer features:** label-flip recall 0.739 to 0.811 and macro-F1 0.908 to 0.936 at alpha 0.1 (macro-F1 significant after Holm, recall gain p = 0.08, so not settled).
- **Held-out attack types:** unseen sign flip, noise and stealth are flagged as attackers in 97 to 100% of rounds (alpha 0.1 and 0.5); unseen label flip is called benign in 92 to 95% of rounds.
- **40-client confusion:** the stealth pair was typed as sign flip because the detector was trained at 20 clients; trained at 40 it types correctly (macro-F1 0.999, six runs).
- **Cost:** 0.036 s per round (20 clients, 18k parameters); 4.2 s (100 clients, 1M parameters); 44 s (1,000 clients, 1M parameters), dominated by the coordinate-wise median.
- **Prototype audit tool:** held-out seed, 27 runs: honest accused 0 to 2.2%, 108 of 108 attacker clients flagged, no honest client flagged (one seed, same setting). It degrades on a new dataset (7.8% honest accused on Fashion-MNIST at alpha 0.1).
- **After Holm correction over 11 key claims:** 8 significant; not significant: soft vs hard binary, class-aware vs binary at alpha 100, peer-feature label-flip recall.

## 7. Scope: what you claim and what you do not
**Claim:** a controlled simulation study of when attack type can be named from updates, at what false-accusation cost, under switching, with calibrated abstention.
**Do not claim:** that attribution improves the global model; that it works on real deployments; that it is novel beyond "to our knowledge"; zero false accusations; automatic blocking.
**Limits (say them yourself):** one simulator, tiny CNN, 20 clients, four author-designed attacks, labels from simulation, network benchmark not yet run, many comparisons.

## 8. The literature in one table (know the closest five)
| Paper | What it does | Gap versus you |
|---|---|---|
| MUD-HoG (Gupta 2022) | Rule-based groups: untargeted, targeted, unreliable, normal; Dirichlet 0.9, up to 47.5% malicious; future work: varying attack types, role switching | rule-based, no type confusion matrix, no abstention |
| TMRGNN (Kunjumon 2026) | Graph network plus GRU; one anomaly score, binary vote; early, delayed, drift attacks | binary, no type, accepts false positives |
| Ma et al. (2025) | Output-layer gradient clustering vs multi-label flipping; IID; NSL-KDD, CICIDS | IID only, label flipping only, binary |
| ABC-FL (Jeong 2022) | Anomalous vs benign under non-IID; average false positive rate 3.56%, 33.33% in one setting | binary, one backdoor |
| FLDetector (Zhang 2022) | Predicts next update, flags inconsistency | binary; assumes early rounds attack-free |
Also know: Krum, FoolsGold, FLTrust, FLAME, SafeFL, FedGT, WaSA (unsupervised, needs no attack labels: be ready to answer "why supervised?").

## 9. Questions you will be asked, with the shape of a good answer
1. **What problem do you solve?** Say the 60-second idea (section 1).
2. **Is this novel? Does TMRGNN already do it?** "In a structured search of three open databases and a full read of the closest papers I found binary detection or rule-based grouping, none reporting attack-type identification with false-accusation cost and abstention. The paywalled search is still to be repeated, so I state it as 'to our knowledge'."
3. **Why simulation and why MNIST?** Control and repeatability on a laptop; labels are known; the network benchmark is the next phase.
4. **Why does your detector fail on label flipping?** Label flip changes only a few output-layer rows, so it resembles honest heterogeneity; held-out test shows it is the hard class.
5. **Your detector trained on your own attacks. Isn't that circular?** Yes within limits; held-out types show outlier attacks transfer and honest-looking ones do not; abstention and calibration are the planned response.
6. **False accusations of 2 to 12% are high.** That is the finding: it rises with skew and attacker share; abstention halves it; the system only flags for review.
7. **Why a random forest and not deep learning?** Tabular, low-dimensional features, small data, interpretable, cheap; a deep model is future work after the baseline is understood. (Deep learning is in the pipeline as the model being protected.)
8. **Which results are statistically solid?** Eight of the eleven key claims after Holm; name the three that are not.
9. **What does persistence do?** Fewer false accusations but lower recall and slower detection; it did not help.
10. **Can you block the attacker?** No: flag for review; permanent exclusion needs evidence a statistical detector cannot give alone.
11. **Why not encryption or secure aggregation?** Section 3.
12. **What is the contribution?** A reproducible client-level evaluation, a map of when attack types are and are not identifiable, and evidence on history and abstention under switching.
13. **What is macro-F1 and why over present classes?** Average F1 per class; classes absent in a condition are excluded because they would otherwise score zero artificially.
14. **What would you do with three more months?** Network benchmark, richer attacks, real deployment constraints.

## 10. How to prepare, concretely
- Explain sections 1 to 3 aloud without notes, twice.
- Draw, from memory, the pipeline: client updates -> features -> random forest -> class probabilities -> abstain/flag -> human review.
- Open `code/detector.py` and `code/fl/features.py` and explain each line; run `python detector.py audit` on the demo model and read the report.
- Be able to say, for any number in the synopsis, how it was produced and which file holds it.
- Ask your supervisor which citation style and page limit apply.
