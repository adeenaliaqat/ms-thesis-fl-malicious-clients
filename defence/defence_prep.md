# Defence preparation (v3 framing)

Assumption: **synopsis / proposal defence** (approval of the plan, not results). You present problem, gap, plan, feasibility, and your small pilot. Read every answer aloud and rewrite it in your own words; you must be able to defend each line.

## 2-minute pitch
1. FL: clients send updates, the server cannot see data, so it judges clients from updates alone.
2. Poisoning: malicious clients can corrupt the global model. Most defences either tolerate attackers or give only benign/malicious.
3. The question: **when can a server safely name a client's attack type, and what does it cost in false accusations?** Wrongly accusing an honest client with unusual data is a real cost.
4. Gap: few methods attribute attack types; the closest assume attackers never change behaviour (two recent papers list switching as future work); evaluation protocols are inconsistent and benign false positives are under-reported.
5. Plan: a server-side framework (features over single-round, short, cumulative, decayed history; calibrated attributor with an abstain option; change detection; class-aware mitigation), tested by simulation on MNIST, Fashion-MNIST and one network benchmark, under non-IID data and switching attackers, ten paired seeds.
6. Four questions: identifiability (RQ1), switching and history design (RQ2), calibrated abstention (RQ3), utility and transfer (RQ4).
7. Own pilot: cumulative history lags after a switch; single-round is a strong baseline; a naive label-flip definition makes 80% of attacker rounds ineffective under strong skew. I changed my design because of it.

## Test history for the defence (all results so far)
| Test | Question | Result | Effect |
|---|---|---|---|
| 1 Open-loop pilot (20 runs) | Can types be told apart; what happens at a switch? | Near-IID saturates; cumulative history lags after a switch (0.986 to 0.883 at alpha 100, 0.734 to 0.661 at alpha 0.1); single-round strong; 80% label-flip rounds ineffective at alpha 0.1 | Source class from held classes; H2 reworded |
| 2 Closed loop, weak attacks (18 runs) | Does acting on attribution help? | Attack cost 3 points; binary = class-aware = oracle (0.936); median 0.789 | Utility claim questioned |
| 3 Closed loop, stronger attacks + soft control (64 runs) | Does naming matter beyond a graded response? | Class-aware +0.019 over hard binary, +0.011 over soft; half from graded response; 12-14% honest flagged at alpha 0.1; median 0.607 | Mitigation exploratory; false accusation is the core |
| 4 Abstention (offline) | Can a threshold control false accusations? | 9.4% to 5.4% for about 9 points recall; cost on label flip; withheld label flip silently benign 92% | RQ3 and H3 reworded |
| 5 Cost check | Is the detector expensive? | 0.036 s/round at 20 clients; 4.2 s at 100 clients x 1M params | Not an obstacle at this scale |
| 6 Large study (1,006 runs) | Do findings hold at scale and on a second dataset? | Heterogeneity dominates; class-aware +0.008 over hard binary at alpha 0.1 (15/18 seeds, p = 0.001), nothing elsewhere; persistence lowers recall; weak attacks and label flipping missed; replicates on Fashion-MNIST | Mitigation stays exploratory; corrected earlier claims (see `notes/results/overnight_results.md`) |

Full answers to the supervisor-style questions on cryptography, attack types, cost, open source, deployment, peer blocking and the Data Science link are in `notes/study/questions_answered.md`.

## Questions and answer outlines

**Basics**
1. *What is FL and why can the server not inspect data?* Clients train locally and send updates; raw data stays put. The server only sees updates, which is both the weakness and the only evidence for detection.
2. *Which attacks, and why?* Sign flipping and additive noise (untargeted model poisoning), label flipping and multi-label flipping (targeted data poisoning). They are the shared menu in the closest papers, so results are comparable. Backdoors, secure aggregation and detector-aware attackers are out of core scope.
3. *What is non-IID and why does it matter?* Clients hold different class mixes, so honest updates differ and a detector may flag honest clients. I test Dirichlet alpha 100, 0.5 and 0.1.

**Gap and novelty**
4. *What is new?* A controlled study of when attack-type attribution can be trusted under heterogeneity and switching, with calibrated abstention aimed at a target benign false-positive rate, plus a test of whether acting on attribution helps. Not a new aggregation rule. The gap is in evaluation and combination.
5. *How do you know nobody did this?* I do not claim it is proven. Searches so far found nothing; the documented systematic search (five databases, four query strings) is in the plan and the claim will be narrowed if something close exists. An arXiv spot check found federated conformal work that protects calibration from malicious clients (Kang et al., 2024), a different problem.
6. *Why is MUD-HoG not enough?* Four client groups from hand-set rules, persistent attackers, metrics are global accuracy and detection ratio, no client-level confusion matrix or benign FPR; switching is its own stated future work.
7. *Why not just robust aggregation?* It tolerates attackers but does not identify them, and the reviewed papers show it can do worse than FedAvg in some settings.
8. *Is binary detection not enough? Why attack type?* An operator excludes a sign-flipping client but audits the data of a label-flipping one. RQ4 tests the benefit directly against binary exclusion (B4), so the claim is evidence-based, not assumed.

**Method**
9. *Features?* Cosine to the median update, cosine to the client's previous update, norm ratio, sign agreement with the median, last-layer per-class statistics; each over single-round, short-window, cumulative and decayed views.
10. *Why history features?* Persistent behaviour is clearer across rounds, but cumulative history lags after a switch; that contrast is RQ2.
11. *Why random forest or boosted trees?* Cheap on CPU, robust to feature scale, interpretable importances, easy to calibrate.
12. *What is calibrated abstention?* If the top calibrated probability is below a threshold the client is labelled unknown. The threshold is set on validation runs so benign false positives meet a target (for example 5%). Because validation and test are not exchangeable under non-IID shift, I report the achieved rate against the target and claim no guarantee.
13. *How do you detect a switch?* CUSUM on each client's class-probability vector; on a signal, the cumulative history is down-weighted or reset.
14. *Your classifier trains on your own simulated attacks. Realistic?* It is a limitation: it models an operator who can simulate known attack types. The unknown class and the held-out-attack test (RQ3) check what happens with an unseen attack.
15. *What if a label-flipping client has no data of the source class?* The attack would be ineffective but still labelled an attacker. My pilot found this for 80% of such rounds at alpha 0.1, so each attacker now draws its source class from classes it holds and I report the share of ineffective rounds.

**Evaluation and statistics**
16. *Why macro-F1 and benign FPR?* Classes are imbalanced; macro-F1 weights classes equally; benign FPR measures the cost of accusing honest clients.
17. *Why ten seeds and Wilcoxon?* The run is the unit; client-rounds within a run are not independent. With five pairs an exact two-sided Wilcoxon cannot reach p below 0.05. Holm correction handles multiple comparisons.
18. *How do you avoid leakage?* Grouped evaluation: all rows from one run (one seed) stay on the same side; hyperparameters are tuned on validation runs only. The pilot used leave-one-seed-out.

**Scope and feasibility**
19. *Can you finish on a laptop CPU?* Small CNN or MLP, a few thousand samples per client, each configuration trained once and features logged. Pilot timing: about 315 s for a 20-client, 20-round run on one thread; 20 runs took 26 minutes on four processes. The full MUD-HoG-size setting is about 20 times heavier (an estimate, about five days for 270 runs on four processes), so the main grid uses pilot or intermediate scale.
20. *Why only 10 to 30% attackers?* Shejwalkar et al. (2022) argue large fractions are unrealistic; the grid still shows how results change with the share.
21. *Why N-BaIoT for networks?* Real traffic from nine IoT devices gives natural heterogeneity instead of a simulated split. It depends on a week-1 download and size check; NSL-KDD is the fallback. Say clearly it is not done yet.
22. *Main limitations?* Simulation only, honest server, no secure aggregation, no detector-aware attackers, no backdoor in the core, tens of clients.
23. *Ethics?* Public datasets only, no human participants.

**Pilot (own evidence, Section 3.6)**
24. *What did the pilot show?* (1) near-IID is a ceiling (macro-F1 0.977 to 0.992 for every design); (2) at alpha 0.1, 80% of static label-flip client-rounds changed no labels, and removing them lifted static macro-F1 from 0.72-0.77 to 0.90-0.94; (3) cumulative history lags after a switch (0.986 to 0.883 at alpha 100, 0.734 to 0.661 at alpha 0.1); (4) single-round features are a strong baseline and history designs mostly trade macro-F1 for lower benign FPR.
25. *Did the pilot support your hypotheses?* The switching lag (now H2) yes. My first version of H2 (decayed beats single-round) no, so I reworded it to a trade-off along the threshold curve. Say that adjusting a hypothesis after a pilot is what a pilot is for.
26. *Is the pilot big enough to conclude anything?* No, and the synopsis says so: 5 seeds, about 20 attackers per condition, reduced scale, no significance tests, std up to 0.16. It supports feasibility and design decisions, not conclusions.
27. *Attacks barely hurt accuracy. Why defend?* The closed-loop pilot measured it: clean 0.943, no defence 0.913, a 3-point gap, and even the oracle reaches only 0.936 (excluding attackers also removes their data), so the achievable gain is about 2.3 points. Say so. The thesis does not rely on an accuracy benefit; it studies false exclusions of honest clients and targeted harm (accuracy on the attacked class), which global accuracy hides, and considers a stealthier attack for more headroom.
27b. *Does naming the attack beat binary detect-and-exclude?* Two pilots. With weak attacks: no (0.936 vs 0.936). With stronger attacks under strong skew (4 seeds): class-aware was about 0.019 better than hard binary exclusion and 0.011 better than a soft binary control, positive in all four seeds, but small and not significance-tested. About half of the gain over hard exclusion is reproduced by simply down-weighting instead of excluding, and most of the targeted-harm reduction too. So the honest claim is: a graded response clearly helps; naming the attack adds little, about a point, and needs more seeds. Do not claim more.
27d. *You first said class-aware excluded 0% honest clients. Was that true?* No. That was a metric error: I counted only full exclusions and ignored down-weighting. Corrected in the second pilot: class-aware affects 14.1% of honest client-rounds vs 12.5% for hard binary at alpha 0.1. Say that you caught and corrected it; it shows rigour.
27e. *What is the main finding of your pilots?* Under strong heterogeneity every detector flags 12 to 14% of honest client-rounds and catches only 65 to 74% of label-flip rounds. The hard part is telling bad from different. That is exactly what RQ1 (identifiability) and RQ3 (calibrated abstention) address, so it is the core of the thesis; mitigation is a secondary experiment.
27f. *Does calibrated abstention work?* In an offline pilot at alpha 0.1, a threshold chosen on a calibration seed cut the honest-accused rate from 9.4% to 5.4% (target 5%) on unseen seeds, for about 9 points of attacker recall; the 2% target was missed (3.8%) and the fold spread was 3 to 4 points, so no guarantee is claimed. The cost falls on label flipping (caught 55% at the 5% target). At alpha 100 there was nothing to trade.
27g. *Does the unknown class catch unseen attacks?* Partly. When one type was withheld, sign, noise and stealth were never silently labelled benign (0%) although most were accused as another known attack; a withheld label flip was silently benign 92% of the time because it mimics honest skewed clients. So the unknown option helps for outlier attacks, not for attacks that look honest. This is the identifiability limit (RQ1) again.
27h. *Does naming the attack improve the global model? You said you dropped that.* We dropped it as a main claim. The large study (18 seeds, 378 closed-loop runs) found a small effect: at alpha 0.1 class-aware was 0.008 better than hard binary (15/18 seeds, p = 0.001) and 0.011 better than soft binary, and no different at alpha 0.5 and 100. It also down-weights more honest clients (11.7% vs 6.7%). So: reported as an exploratory result, about one point, strong skew only.
27i. *Your pilot said half of the gain was a graded response. Now?* That was wrong: with 18 seeds soft binary is not better than hard (-0.003, p = 0.93). The 4-seed pilot overestimated both effects (0.019 vs 0.008). Say this plainly; it shows why you ran the larger study.
27j. *Why were the first grid numbers low at 10% and 20% attackers?* A metric artifact: macro-F1 averaged over all five classes counted absent classes as zero. Corrected to average over classes present (0.87-0.93 at alpha 0.1). Mention that you found and fixed it.
27k. *Which results are most solid?* Replicated across datasets and many seeds: heterogeneity is the dominant difficulty (honest accused 0% / 1.5% / 6.9% at alpha 100 / 0.5 / 0.1, label-flip recall 0.98 / 0.90 / 0.69); label flipping is hardest; a detector trained at one heterogeneity level or attack strength does not transfer; switching must be in training data; Fashion-MNIST reproduces the pattern.
27l. *What failed?* Persistence (lower recall at every alpha, p < 0.001), decayed features alone (worse than single-round), the untuned CUSUM reset (marginal), thresholds from few calibration seeds (target met in only 60-67% of folds), and weak attacks (half-strength noise missed 27-91% depending on alpha).
27m. *Is the full-size setting feasible on a laptop?* Yes: four runs at 40 clients, 40 rounds, 4 epochs, 1,500 samples took about 58 minutes each in parallel on six cores. The whole 1,006-run study took about 12 hours unattended.
27n. *Open issues?* Type confusion at 40 clients with alpha 100 (attacks detected but mis-named); late-round false accusations when the detector is trained on shorter runs; no significance test on targeted harm; one simulator and one attack implementation per type.
27c. *Why is median aggregation so bad (0.789)?* Under strong label skew honest updates differ a lot, so a coordinate-wise median discards useful signal and falls below plain FedAvg. It matches the literature note that robust aggregators can underperform FedAvg, and it is a useful baseline result.
28. *Is six questions too many?* It is four now, and RQ1 reuses the same logs as RQ2.
29. *What if the supervisor says the scope is too big?* Cut order: stealthy attack, second network dataset, MUD-HoG run, backdoor, low-quality client class, then Fashion-MNIST. Never the network experiment.

## Papers you must know cold (read before the defence)
| Paper | Know |
|---|---|
| Gupta et al. 2022 (MUD-HoG) | Short and long gradient history, 4 client groups, persistent attackers, switching as future work |
| Ma et al. 2025 | Multi-label flipping, output-layer clustering, NSL-KDD, IID only, changing strategy as future work |
| Jeong et al. 2022 (ABC-FL) | Non-IID benign clients, binary output, FPR spike of 33.33% in one case |
| Dou et al. 2025 (SafeFL) | Per-round decisions, synthetic data, binary |
| Xie et al. 2023 | On-off attacks evade history-based defences |
| Kunjumon et al. 2026 (TMRGNN) | Closest temporal competitor; only the abstract was read, so read it |
| Shejwalkar et al. 2022 | Realistic threat models |
| Kang et al. 2024 | Federated conformal prediction robust to malicious clients (different role from yours) |
| Baruch et al. 2019 | Small in-distribution perturbations evade defences (stealthy attack, stretch) |

## 7-day plan
| Day | Do |
|---|---|
| 1 | Read `docs/MS_Thesis_Synopsis_v3.docx` end to end; mark anything you cannot explain; fix the supervisor name |
| 2 | Run the 4 search queries in all 5 databases; log counts in `literature/search_log.md` |
| 3 | Read TMRGNN, and the future-work sections of MUD-HoG and Ma et al.; write down the exact sentences |
| 4 | Build 10-12 slides: problem, gap table, 4 RQs and hypotheses, framework, evaluation design, pilot findings, feasibility and plan |
| 5 | Answer questions 1-29 aloud without notes; rewrite weak answers |
| 6 | Mock defence with a friend or supervisor; time the pitch |
| 7 | Final read of the synopsis and slides; rest |


## Addendum: feature experiment and detector check (18 Dec)
- Peer-similarity features lift label-flip recall at alpha 0.1 from 0.739 to 0.811 (macro-F1 +0.027, Holm p 0.008); recall gain itself p 0.08, so call it promising. See notes/results/feature_exp_results.md.
- Prototype audit tool: 27 held-out runs, honest accused 0 to 2.2%, 108/108 attackers flagged, 0 honest flagged; out-of-setting (Fashion-MNIST, weaker attacks, 40 clients) it degrades. See notes/results/detector_check_results.md.
- Likely question: Is 100% client flagging believable? Answer: one held-out seed, same simulator and attack settings, so it is an in-setting sanity check, not generalisation evidence; the stress table shows where it fails.

- Literature: see literature/related_work_summary.md. Verdict: partially novel; no abstract found that assigns attack TYPE. Expect: 'why supervised typing when unsupervised detectors (WaSA) need no attack labels?' and 'does TMRGNN already do this?' (abstract says binary detection, full text not read).

- Significance (notes/results/significance_holm_results.md): Holm over 11 key claims leaves 8 significant; not significant: soft vs hard binary (0.93), class-aware vs binary at alpha 100 (0.057), peer-feature label-flip recall gain (0.16). Fashion-MNIST transfer: peer features cut honest accusations at alpha 0.1 (9/10 seeds, Holm p 0.035); macro-F1 and label-flip recall gains not significant. Say 'promising, not settled'.

- Corrected after reading full texts: Ma et al. 2025 does not list switching as future work (only Gupta/MUD-HoG does). MUD-HoG already separates untargeted, targeted, unreliable and normal clients by rules, so say 'rule-based differentiation, no per-client type confusion matrix, no abstention'. TMRGNN gives one anomaly score and a binary vote.
