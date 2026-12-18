# What this thesis is, why it matters, and whether it can be done

Plain-language answers to: what are we doing, why FL, why hashing and keys do not solve it, what is the gap, what is the pitch, and can it be done.

## 1. What exactly are we doing?
In federated learning (FL) many participants (hospitals, banks, phones, IoT devices) train one shared model without handing over their data. Each round they send **model updates** to a server.

The problem: a participant can send a **poisoned update**. The server cannot look at that participant's data, so it can only judge the update itself.

**This thesis builds and tests a server-side detector that does more than say "bad or not". It says what kind of misbehaviour a client is showing (sign flipping, noise, label flipping), or says "not sure", and it must not accuse honest clients whose data are simply different.**

## 2. "There is already hashing, signing and secure keys for updates. So what is the point?"
This is the most important question. Short answer: those tools protect a different thing.

| Tool | What it proves or protects | What it cannot tell you |
|---|---|---|
| Hash / digital signature | The update really came from client X and was not altered in transit | Whether client X's update is **honest** |
| TLS / encryption | Nobody can read or tamper with the update on the network | Same |
| Authentication, access control | Only registered clients take part | A registered client can still be compromised or malicious |
| Secure aggregation | The server sees only the **sum** of updates, which protects each client's privacy | It **hides** the individual updates a detector needs (see limit below) |

A malicious client holds valid keys and sends a perfectly signed, perfectly encrypted, **poisoned** update. Cryptography verifies *who sent it*, not *whether training was done honestly*. Proving honest training cryptographically (verifiable computation, zero-knowledge proofs) exists but is far too expensive for normal model training. So statistical detection from the updates remains the practical tool.

**Honest limit:** if secure aggregation is switched on, the server cannot inspect individual updates and this method does not apply. The thesis therefore targets settings where updates are visible to a trusted aggregator (for example a cross-silo federation of organisations, or an IoT operator). Privacy-compatible identification exists (FedGT) and is future work. Say this openly in the defence; it is a delimitation, not a flaw.

## 3. "Then what is the point of FL at all?"
Because in many cases the data **cannot or should not move**: patient records (law and ethics), bank transactions, data on millions of devices (bandwidth, privacy). FL lets you learn from it anyway. The price is that you now trust participants you cannot inspect. That trust problem is exactly what this thesis addresses.

## 4. The goal and a sharper pitch
**Goal:** find out when a server can safely name a client's attack type from its updates, and whether acting on that helps the shared model.

**Hook (use this instead of the bland pitch):**
> "In federated learning, a client can be *bad* or just *different*. A hospital with a rare patient mix sends unusual updates, but it is honest. A compromised client sends poisoned updates, but it is signed and encrypted like everyone else. Existing detectors mostly answer 'suspicious or not' and assume attackers never change tactics. I study when a server can tell bad from different, name the attack, keep false accusations of honest clients under control, and whether naming the attack actually protects the model better than just throwing suspects out."

Why this matters to an operator: excluding a sign-flipping client is safe, but a label-flipping client may have a data problem worth auditing, and wrongly excluding an honest-but-different hospital is costly.

## 5. The gap (what the world has not done) and our fix
| Gap in existing work | How we address it |
|---|---|
| Most detectors output benign/malicious only | Per-client, per-round attack-type attribution plus an "unknown" option |
| Closest multi-class work (MUD-HoG) assumes attackers never change behaviour; two papers list switching as future work | Switching schedules and a study of single-round, short, cumulative and decayed history (RQ2) |
| Honest-but-different clients get accused, and benign false positives are under-reported | Heterogeneity levels, benign false-positive rate reported everywhere, calibrated abstention aimed at a target FPR (RQ3) |
| No common client-level per-class evaluation protocol | One reproducible protocol (precision, recall, F1 per class, benign FPR, detection delay, global accuracy, seeds, tests) |
| Unclear when attacks are indistinguishable from heterogeneity | Identifiability map (RQ1) |
| Unknown whether naming the attack actually helps | Closed-loop comparison against binary exclusion and robust aggregation (RQ4) |
| Mostly image data | One image and one network benchmark under the same protocol |

Caveat: this is a gap in **evaluation and combination**, not a missing technique, and novelty is **not proven** until the documented literature search is done.

## 6. Scope
**In:** simulation on a laptop CPU; three attacks (sign flip, noise, label flip); non-IID by Dirichlet; static and switching attackers; MNIST (+ Fashion-MNIST) and one network benchmark; honest server; visible updates.
**Out (stated in the synopsis):** secure aggregation, backdoors, detector-aware adaptive attackers, thousands of clients, real deployment, any claim of beating every published defence.

## 7. Can it be done? Will I be able to do it?
**Yes for the core, with limits. What exists already (not plans):**
- A working FL simulator, attack library with unit checks (all pass), feature logger and attributor.
- A real 20-run pilot (open loop) with findings, and a closed-loop pilot (this round, Section 8).
- Timing: about 315 s for a 20-client, 20-round run on one CPU thread; 20 runs took about 26 minutes in four parallel processes.

**What I can do:** write and run the code, run the experiments on this laptop, analyse the results, draft the thesis chapters and slides, and prepare you for the defence.

**What I cannot guarantee or do alone:**
1. **Positive results.** Hypotheses can fail (one already partly did). A negative result is still a thesis if it is explained.
2. **Compute.** The full grid is days of CPU time. It must be cut to pilot or intermediate scale, decided by timing.
3. **N-BaIoT.** Not yet downloaded or checked; NSL-KDD is the fallback.
4. **Literature search in paywalled databases** (IEEE, ACM, Scopus) needs your institutional access, and I could not read some papers in full (for example TMRGNN).
5. **Your understanding.** You must be able to explain every choice at the defence. I can teach it and quiz you, but I cannot attend it for you.
6. **Your supervisor's decisions.** They may reshape the scope.

**Realistic outcome tiers:** Minimum (safe): simulator, three attacks, MNIST, static vs one switch, history designs, client-level metrics, closed-loop test. Target: plus network benchmark, abstention, three heterogeneity levels. Stretch: stealth attack, MUD-HoG run, second network set.

## 8. Closed-loop test (what happens when the server acts on attribution)
See `closed_loop_results.md` once the runs finish. It is the first real evidence for RQ4.
