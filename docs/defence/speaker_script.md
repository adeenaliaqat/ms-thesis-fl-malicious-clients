# Speaker script

One block per slide, in the order shown. Say it in your own words; keep every number and caveat.

## Slide 1

Good morning. My name is Adeena Ali, and this is my thesis synopsis on detecting and classifying malicious clients in federated learning. Dr. Mubbashar Saddique is my supervisor. In the next fifteen minutes I will explain the problem, what I tested so far, what the results say honestly, and what I plan to do in the thesis. I will also say clearly where the evidence is weak.

## Slide 2

In federated learning many clients train a shared model, but the server never sees their data, only the model updates they send. That is good for privacy, but it creates a security problem: a malicious client can poison the shared model by sending a bad update, for example by flipping signs, adding noise, or training on flipped labels. The difficulty is that an honest client with unusual data also looks different from the others. Most defences answer one question, is this client bad. I ask more: which kind of attack is it, how sure are we, and what does it cost an honest client if we are wrong.

## Slide 3

A natural question is why we do not just use encryption, signatures or secure aggregation. Those tools prove who sent an update and that it was not changed in transit. But a correctly signed update can still be poisoned. Secure aggregation even hides individual updates, which makes inspecting them harder. So the remaining gap is behavioural: judging the content of valid updates. That is what this thesis studies.

## Slide 4

I have four research questions. First, identifiability: how well can the attack type be told from updates alone, and where is it indistinguishable from honest heterogeneity. Second, switching: what happens when an attacker changes attack. Third, calibrated abstention: can a confidence threshold control false accusations, and what does it cost in recall. Fourth, transfer to a network-traffic benchmark, which I have not run yet. Separately, I looked at whether acting on the attack type improves the global model, but I treat that as exploratory, not as a claim.

## Slide 5

This is the Level 1 detector. For every client in every round, the server computes twelve features from the update: similarity to the median update, similarity to the client's own previous update, norm ratio, sign agreement, output-layer statistics, and a decayed history of each. A random forest classifier labels the client as benign, sign flip, noise, label flip or stealth. If the confidence is low it abstains, and persistent suspects are flagged for a human to review. It never blocks anyone automatically. It is a research prototype.

## Slide 6

This is what was actually run. A simulator with twenty clients and a small CNN of about eighteen thousand parameters, on MNIST and Fashion-MNIST, with Dirichlet label skew at three levels. Attackers are static, switch once, or alternate. In total about a thousand runs on one laptop CPU over about twelve hours, with fifteen to eighteen seeds per condition. Everything is a simulation, which gives control and repeatability, but it also limits what I can claim.

## Slide 7

First result: heterogeneity dominates. When clients are nearly identical, the detector names the attack almost perfectly, macro-F1 about one. At moderate skew it is 0.97, and at strong skew it drops to 0.91 with about four percent of honest rounds accused. The weak class is label flipping, because a label flip changes only a few output-layer rows and looks like honest heterogeneity. Switching and alternating attackers gave similar scores, so the detector is not simply fooled by a change of attack.

## Slide 8

Second result, and the heart of the thesis. At strong skew, the more attackers there are, the more honest clients are wrongly accused, from 2.3 to 6 percent, and the harder label flipping becomes to detect, recall falling from 0.86 to 0.53. Honest clients with unusual data are being mistaken for attackers. That is the bad-versus-different problem, and it is why I include calibrated abstention and a human review step instead of automatic blocking.

## Slide 9

I then tried to improve label-flip detection using the saved raw updates, without rerunning the simulator. Adding features that compare each client to its nearest peers raised label-flip recall from 0.74 to 0.81 and macro-F1 from 0.91 to 0.94, and cut false accusations from 3.8 to 2.5 percent. After Holm correction the macro-F1 gain is significant, but the recall gain is not, so I call this promising, not settled. On Fashion-MNIST the false-accusation drop at strong skew is significant, but the other gains are not.

## Slide 10

A fair worry is that I trained the detector on my own attacks. So I retrained it with one attack type removed and tested on that unseen type. Unseen outlier attacks, sign flip, noise and stealth, were flagged as attacks in 97 to 100 percent of rounds at strong skew. But an unseen label flip was called benign in 92 percent of rounds. So the detector generalises to new attacks that behave like outliers, but not to attacks that look like honest heterogeneity. Also, unseen types get assigned to known classes, so type naming itself does not generalise.

## Slide 11

Does naming the attack improve the global model? I report this as exploratory. Excluding detected clients helps a lot compared with no defence or the median. Class-aware handling beats plain exclusion by only about 0.8 accuracy points at strong skew, which is significant over eighteen seeds, but small, and it vanishes at milder skew. Soft down-weighting is no better than hard exclusion. So I do not claim that attribution improves the global model; the value of naming is in reporting and triage.

## Slide 12

Because I ran many comparisons, I applied a Holm correction over the eleven key claims. Eight survive. Three do not: soft versus hard binary, class-aware versus binary at near-IID data, and the label-flip recall gain from the peer features. I also recomputed the main p-values from the raw run files and they reproduced exactly. I would rather show you the three that failed than hide them.

## Slide 13

I also packaged the detector as a small command-line audit tool. It reads logged updates and writes a per-client, per-round report with class probabilities, an uncertain flag, and a review flag. Trained without one seed and tested on twenty-seven held-out runs, it accused at most two percent of honest rounds and its review flag found all 108 attacker clients with no honest client flagged. That is one held-out seed in the training setting. Applied to Fashion-MNIST without retraining it accused 7.8 percent of honest rounds at strong skew, and on weaker attacks it caught only 68 percent. So the detector must be calibrated on the target setting.

## Slide 14

I ran a structured search of arXiv, OpenAlex and Crossref, 24 query strings, and read the closest papers in full where I could. TMRGNN, from 2026, detects malicious clients over time, but it outputs one anomaly score and a binary vote. MUD-HoG separates groups of clients by rules and lists varying attack types and role switching as future work. Ma et al. work on label flipping with IID data. ABC-FL separates anomalous from benign clients. I found no paper that reports naming the attack type with false-accusation cost and abstention. I state that as to our knowledge, because the paywalled databases are still to be searched.

## Slide 15

I want to be direct about the limits. This is a simulation with one small model and twenty clients. The four attacks are my own designs, and the detector was trained on them. The network-traffic benchmark is planned but not run, so the phrase distributed networks in the title is ahead of the evidence until that is done. Novelty is stated as to our knowledge. And many comparisons mean that only the key claims are corrected. These are the reasons the thesis plan includes the network benchmark and calibration on the target setting.

## Slide 16

The plan fits three months on a laptop. In month one I finish the structured literature search, check the N-BaIoT download, and fix the attacks and baselines. In month two I add the improved features, calibrated abstention and the network benchmark. In month three I run the cross-dataset evaluation, write up, and release the code. The main risks are that the network benchmark may need rescoping and that label-flip gains may stay small, and I will report either outcome.

## Slide 17

To summarise the contribution. First, a reproducible client-level evaluation that reports false accusations of honest clients, not just recall. Second, a map of when attack types can and cannot be told from honest heterogeneity, including attackers that switch and attack types never seen in training. Third, an open-source prototype that audits logged updates and flags clients for review. This is a Level 1 detector, a research prototype, not a finished product, and I have been careful to say where the evidence stops.

## Slide 18

Thank you. I would be glad to take questions, and I will say clearly if something is outside what I have tested.
