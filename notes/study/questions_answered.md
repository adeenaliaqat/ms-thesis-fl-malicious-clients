# Your questions, answered (study notes)

Written 2026-12-17. Evidence references: Test 1 = open-loop pilot, Test 2 = closed-loop pilot (weak attacks), Test 3 = closed-loop experiment with stronger attacks and a soft control, Test 4 = abstention pilot, Test 5 = detector cost check. (These are *tests*; the synopsis files are v1 to v7. Do not mix the two numberings.)

## 1. Hashing, keys, encryption: do they apply, and what problem remains?
They apply, and they are assumed to be in place. They protect **the channel and the identity**: hash/signature = this update came from client X and was not altered; encryption = nobody reads or tampers with it in transit; access control = only registered clients join.

What remains: **none of them tells you whether client X trained honestly.** A compromised or malicious client has valid keys and sends a perfectly signed, encrypted, *poisoned* update. The crypto is working correctly and the model is still damaged.

Secure aggregation (Bonawitz et al., 2017, CCS) hides individual updates so the server sees only the sum. It protects privacy but removes exactly the evidence a detector uses. So this thesis is for settings where a trusted aggregator sees individual updates (cross-silo federations, IoT operators). State this as a delimitation.

Cryptographic proof of honest training (verifiable computation, zero-knowledge proofs) exists in principle but costs far more than the training itself, so it is not the practical tool today. (I have not benchmarked these; say "costly" and do not quote numbers.)

## 2. Types of attacks, what they contain, how harmful, why
| Attack | What the update contains | Attacker's purpose | Harm measured in our tests | Detectability in our tests |
|---|---|---|---|---|
| Sign flipping | The honest update multiplied by -1 | Stop or reverse learning (sabotage) | Part of the mix below | Caught ~90-100% |
| Additive noise | Honest update plus random noise | Degrade the model | Same | Caught ~95-100% |
| Label flipping | Update trained on relabelled data (class A shown as class B) | Targeted errors on chosen classes while overall accuracy looks fine | Targeted harm 0.088 recall loss on attacked classes at alpha 0.1, no defence | Hardest: ~55-74% caught at strong skew |
| Stealthy (our simple version) | Small shift from the honest mean, colluding pair | Evade defences | Part of the mix | Caught ~96-100% (too easy, identical colluders) |

Mix of all four at 30% attackers, alpha 0.1: accuracy 0.945 clean vs 0.865 undefended (8 points). At alpha 100 the same attacks cost under 1 point. With weaker attacks (Test 2) the cost was 3 points.

Not tested (state as out of scope): backdoors (hidden trigger), free-riding (sending nothing useful), model replacement/scaling, detector-aware adaptive attackers, privacy attacks such as gradient inversion (a different threat).

Risks by domain: wrong medical predictions, intrusion detectors that miss attacks, biased models; for operators, wasted trust in a bad participant.

## 3. Why is this approach "better"? What is in my head? What will the results be?
Do **not** say "better". Say **different and complementary**:
- Robust aggregation (median, Krum) tolerates attackers but never says who or what. In Test 3 median collapsed (0.607) under strong skew.
- Binary detectors say suspicious or not. Ours names the type, can abstain, and studies switching.
- FLTrust needs a clean dataset at the server; ours does not.
- MUD-HoG (closest) is rule-based and assumes persistent attackers; ours is learned and tests switching.
- Crypto proves identity, not honesty (Section 1).

What you offer: a protocol, a map of when attribution works, and honest numbers on the false-accusation cost. **Results so far (real):** cumulative history lags after a switch (Test 1); every detector flags 12-14% of honest client-rounds at strong skew (Test 3); abstention halves that for about 9 points of recall, cost on label flip (Test 4). **Not shown:** that naming the attack improves accuracy.

## 4. Are existing solutions expensive? Is ours?
- TLS/signatures/hashes: cheap. Secure aggregation: noticeable extra communication and computation, grows with participants. Homomorphic encryption and zero-knowledge training proofs: much heavier. (Qualitative; I did not benchmark them.)
- **Ours, measured (Test 5):** 0.036 s per round at 20 clients and 18,378 parameters; 0.11 s at 100 clients; 4.2 s at 100 clients and 1 million parameters; 44 s at 1,000 clients and 1 million parameters (single thread, unoptimised, 3.8 GB update matrix). One pilot training round took about 16 s. Cost is not the obstacle at pilot or cross-silo scale; very large federations need coordinate sampling or parallel code.

## 5. Open source?
Yes, realistic. Release the simulator, attack library, detector, experiment scripts and the evaluation protocol with a clear licence (MIT or Apache 2.0) and seeds so results reproduce. Check first: your university's IP rules and your supervisor's agreement; dataset licences (MNIST, N-BaIoT, NSL-KDD). A plug-in for an existing FL framework is possible but I have not checked any framework's API.

## 6. System/software or just shell scripts?
Recommended Level 1 form: a **Python package with a command-line tool**: (a) offline audit mode, which reads logged updates and writes a per-client, per-round report (features, class probabilities, abstain flag); (b) an aggregation wrapper for a simulator or framework. Shell scripts are only for launching experiments (as in `run_closed_loop_pilot2.ps1`). Not a deployed service for the thesis.

## 7. "Naming the attack does not help accuracy. How do we work around it?" (and your claim that Test 2 proved it false)
Correction: the evidence is mixed, not a proof. Test 2 (weak attacks): no gain. Test 3 (stronger attacks, 4 seeds): class-aware +0.019 over hard binary and +0.011 over a soft binary control, positive in all four seeds, small, untested; about half of the gain over hard exclusion is just a gentler response. So: **the claim is dropped from the synopsis (done in v7) and mitigation is exploratory.**

Work-arounds, all legitimate:
1. Value of attribution is **information**, not accuracy: audit and forensics, per-type response, evidence for a human reviewer. Measure operator-centred things (false accusations, time to identify, targeted harm) and say so.
2. Keep attribution as an **alerting** tool; mitigation is optional.
3. If you later want a utility claim, it needs longer tests (more seeds, more heterogeneity levels, stealthier attacks, significance tests). That is future work, not Level 1.

## 8. "Honest clients get flagged, so we should stop and try other approaches. Right?"
**Half right.** Drop the utility claim: yes, done. But the flagging of honest clients is **not a dead end, it is the finding**: it is the "bad vs different" problem and the strongest result you have. What to improve (each is a candidate test):
1. Persistence rule: accuse only after k consecutive rounds (cheap; likely cuts false accusations).
2. Compare each client with its own history and with peers that have similar data (heterogeneity-aware features).
3. Recalibrate probabilities (isotonic or Platt) and use more than one calibration seed.
4. Class-specific thresholds (label flip needs a different trade-off from sign flip).
5. Test on the network benchmark where heterogeneity is natural.
6. Run ten seeds with significance tests on the main comparisons.

## 9. Peers: block an attacker once flagged?
Raises exactly the right concerns: false blocking harms honest participants (often those with unusual or minority data, which is also a fairness issue), a statistical detector cannot prove intent, and attackers can switch. Level 1 design: **flag, down-weight or quarantine for human review, never automatic permanent blocking**, with a logged evidence trail. In the simulation we know the ground truth; in deployment we never do, which is why abstention and evidence thresholds matter.

## 10. Using existing attack knowledge to simulate attackers
That is what we do. Attacks follow published recipes (Tolpegin et al. 2020 label flipping; Fang et al. 2020 local model poisoning; Baruch et al. 2019 stealthy shifts; Bagdasaryan et al. 2020 backdoors, out of scope). There is no public dataset of real FL attacks in the wild (Shejwalkar et al. 2022 argue real production attacks are poorly documented), so simulation from published methods is the standard. Other published attacks (for example Min-Max/Min-Sum, inner-product manipulation) can be added later; **verify those citations before use**.

## 11. Relating this to Data Science (your BS in EE from ITU, MS Data Science at UOL)
It is applied data science on behaviour data: feature engineering from update statistics; supervised classification with class imbalance; probability calibration and thresholding under a cost for false alarms (decision theory); change detection over time (CUSUM comes from signal detection, an EE strength); experimental design with seeds, paired tests and uncertainty; and an ethics and fairness angle (flagging honest minority-data clients). Your EE background (detection theory, signals, networks, IoT) is a real asset here; say so at the defence.

## 12. Level 1 and "cut ourselves some slack"
Yes. Level 1 means a research prototype that shows the idea in simulation, with honest limits. It is not a production, zero-error, deployed system. The synopsis says this (Section 1.7).

## 13. Am I asking the right questions?
Yes, mostly: scope, cost, peers, ground truth, open source, deployment and relation to your field are exactly what examiners ask. Add these to your worry list: (a) **how realistic is the threat model** (30% attackers, simulated attacks); (b) **what is ground truth in deployment** (there is none, only evidence); (c) **fairness** of flagging honest-but-different clients; (d) **reproducibility**. One correction: do not abandon the false-accusation problem; build the thesis on it.

## 14. What goes in the synopsis, which tests, how the idea came to life
Already written into `docs/MS_Thesis_Synopsis_v7.docx`: Section 1.7 (how the idea developed, Table 1.1 listing the five tests, Level 1 scope), Section 3.6 (all results), updated abstract, RQs, hypotheses, delimitations. Your personal motivation for choosing this topic is not in the files; add one honest sentence about it in 1.7.

## How the tests fit the detector you want to build
Simulator and attack library (Tests 1-3) -> feature logger and history designs (Test 1) -> attributor and abstention (Tests 3-4) -> optional mitigation (Tests 2-3, now exploratory) -> cost and deployment (Test 5). Remaining for the thesis: change detection (CUSUM), network benchmark, more seeds and heterogeneity levels, significance tests, persistence rule.
