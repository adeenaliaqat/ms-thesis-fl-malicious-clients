# Related-work summary and novelty verdict (2026-12-18)

Method and limits: see `search_log.md` (arXiv, OpenAlex, Crossref queried by script; 10 query strings, 431 unique records from 2017 on, 276 after a title filter). Paywalled databases were not searched directly. TMRGNN, Ma et al. and ABC-FL were read at abstract level only (full text not retrieved), so statements below are about what their abstracts claim.

## Verdict: partially novel, not proven
- No paper found in this search whose abstract says it assigns a malicious FL client to one of several attack TYPES from updates alone. The closest items detect malicious versus benign (binary) and typically report recall or accuracy.
- Search limits: title filter plus abstract keyword scan; paywalled databases were not searched; abstract-level reading only. "Not found" is not "does not exist". The claim must be worded as "to our knowledge, in a search described in Section X".
- Closest competitor is MUD-HoG (evaluates four attack types but classifies as malicious/unreliable, not by type) and TMRGNN (temporal, handles delayed, coordinated and slow-drift attacks under non-IID; the abstract reports recall only).

## Verified identifiers
- Shejwalkar et al., Back to the Drawing Board, IEEE S&P 2022: DOI 10.1109/SP46214.2022.9833647 (Crossref, by research agent)
- Meidan et al., N-BaIoT, IEEE Pervasive Computing 2018: DOI 10.1109/MPRV.2018.03367731 (Crossref)
- Shejwalkar & Houmansadr, Manipulating the Byzantine, NDSS 2021: DOI 10.14722/ndss.2021.24498 (Crossref)
- Xie, Koyejo, Gupta, Fall of Empires: Breaking Byzantine-tolerant SGD by Inner Product Manipulation, arXiv 1903.03936 (title confirmed on arXiv; venue not checked)
- MUD-HoG: Gill/Gupta et al., "Long-Short History of Gradients Is All You Need", DOI 10.1007/978-3-031-17143-7_22 (OpenAlex; abstract not retrieved; the synopsis cites it as Gupta et al., 2022, so check the author list against the Springer page)
- TMRGNN: IEEE OJ-COMS 2026, DOI 10.1109/ojcoms.2026.3673841 (Semantic Scholar abstract retrieved)
- Ma, Zhao, Tian, Sci. Rep. 15, 2025, DOI 10.1038/s41598-025-09672-x (abstract retrieved)

## Closest papers and gap
| Paper | What its abstract says | Gap versus this thesis |
|---|---|---|
| TMRGNN (2026) | Graph attention over parameter, gradient, prediction and communication graphs plus GRU; recall 1.0 early, 0.91 to 0.97 delayed, 0.85 to 0.90 slow-drift at 30% malicious | Binary detection; no attack-type output; reports recall; no abstention; heavy model |
| MUD-HoG (2022) | Long and short gradient history detects malicious and unreliable clients; four attacks, up to 47.5% malicious | Does not name the attack; headline metric accuracy and detection ratio; persistent attackers |
| Ma et al. (2025) | Output-layer gradient clustering against multi-label flipping; MNIST, FMNIST, NSL-KDD, CICIDS-2017 | Label flipping only; binary filtering; useful precedent for output-layer features and NSL-KDD |
| ABC-FL (2021) | Classifies anomalous versus benign clients under non-IID | Binary; the type of anomaly is not identified |
| FedGT (2023) | Identifies malicious clients under secure aggregation by group testing | Identification means who, not which type |
| Honest Score selection (2023) | Client selection against label flipping under non-IID | Single attack; selection rather than classification |
| HADF (2026) | Hybrid defence against poisoning and identity-based attacks | Defence framework; abstract-level only; check for typing |
| WaSA (2026) | Unsupervised offline detection of malicious clients, avoids needing prior attack types | Argues against supervised type knowledge; a point your defence must answer (why supervised typing) |

## Suggested synopsis sentences
1. "In a structured search of arXiv, OpenAlex and Crossref (Appendix A), we found detectors that separate malicious from benign clients, including under non-IID data and temporal attacks, but none whose abstract reports assigning a client to an attack type from its updates; this thesis therefore studies attack-type identification as an open question rather than a settled gap."
2. "Because several detectors, such as TMRGNN and MUD-HoG, already handle temporal behaviour, the contribution is not temporal detection itself but the reporting of type, the cost of false accusation of honest non-IID clients, and calibrated abstention."
3. "Supervised typing assumes known attack classes; we therefore include an abstention option and evaluate on unseen attack strengths, and we compare against unsupervised detectors such as WaSA in the related work."

## Red flags
- A later full-text read could reveal typing inside TMRGNN, HADF or others; do it before the defence for those three.
- The 2026 papers appear on a 2026 date; confirm they are indexed with the dates stated.
- WaSA-style unsupervised arguments undermine the need for typing; prepare an answer (typing helps triage and enables type-specific response, but is not proven to improve the global model).


## Full-text verification (18 Dec, after the abstract-level pass)
- TMRGNN (full text, OJ-COMS open access): five attack types (label flip, backdoor, free-rider, gradient lie, drift); ONE anomaly score per client, binary decision by voting (2 of last 4 rounds); no type output; attacks start early, late or drift (no switching between types); precision as low as 0.63 under non-IID; future work: adaptive/colluding adversaries, uncertainty-based thresholds, personalised baselines. Verdict unchanged: no attack-type identification.
- MUD-HoG (arXiv 2208.10273, full text): rule-based pipeline separates untargeted (sign flip, noise), targeted (label flip), unreliable, and normal clients (Dirichlet 0.9, 40 clients, up to 47.5% malicious); future work explicitly names attackers that vary attack types and clients that switch roles over time. NOTE: it does route clients to different categories, so describe it as rule-based partial differentiation, not as binary.
- Ma et al. (Sci. Rep. 2025, full text): IID data, homogeneous models, at most 40% attackers; future work names multi-round history for non-IID. It does NOT list changing strategies over time as future work (earlier synopsis text was wrong and is corrected).
- ABC-FL (arXiv full text): average FPR 3.56%, 33.33% in the 00-60-40 case, MNIST digits 0-5 plus Fingers dataset: synopsis numbers verified.

- Verified from full text (18 Dec): SafeFL = Dou et al. 2025 'Toward Malicious Clients Detection in FL' (arXiv 2505.09110): synthetic dataset from global-model trajectory, per-round detection without permanent removal, hybrid attacks, FEMNIST and class-group non-IID; FLDetector (arXiv 2207.09209): next-update prediction, flagged after multiple inconsistent iterations, MNIST/CIFAR10/FEMNIST, non-IID degree 0.1 to 1.0; FedGT (arXiv 2305.05506): cross-silo, MNIST/CIFAR-10/ISIC2019, data poisoning, privacy vs group size; Ma et al.: FLDetector assumed attack-free first 50 rounds, Krum/median/trimmed mean sometimes worse than FedAvg, NSL-KDD and CICIDS-2017. Gupta et al.: targeted attackers share a common objective, firm decision after two consecutive detections.
- ERROR FOUND: JMLR 2023 'Attacks against FL Defense Systems and their Mitigation' is by Lewis, Varadharajan, Noman (not Xie et al.); fixed in reference list and text. Reference 'Adaptive adversaries...' (ePrint 2025/510) authors added: Szelag, Chin, Yip.
