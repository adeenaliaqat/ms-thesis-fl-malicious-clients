# What changed in MS_Thesis_Synopsis_v3.docx

v3 is a rewrite around the idea in `idea_v3.md`. Your original synopsis and v2 are untouched in `docs/`.

## The idea in one line
Map when a server can name a client's attack type from updates alone (under non-IID data and behaviour switching), how history design and calibrated abstention trade attack recall against benign false positives, and whether acting on attribution improves the global model.

## Changes against v2
| Where | Change |
|---|---|
| Abstract, keywords | Rewritten around "when can attribution be trusted"; adds calibrated abstention; mentions the pilot |
| 1.1 | Third motivation now includes the cost of false accusation and regimes where attacks cannot be told from heterogeneity |
| 1.2 | Problem restated as a decision with an abstain option and a false-accusation cost |
| 1.3 | **Six RQs cut to four**: RQ1 identifiability, RQ2 switching and history design, RQ3 calibrated abstention, RQ4 utility and transfer. Hypotheses H1 to H4 |
| 1.4 | Five objectives matching the four RQs |
| 1.5 | Scientific significance and Contribution rewritten |
| 2.7, 2.10 | N-BaIoT mentioned; gap statement adds (d) abstention-based FPR control and (e) cross-domain evidence; "nature of the gap" cites Kang et al. 2024 and states no coverage guarantee |
| 3.1 | Five stages mapped to RQ1 to RQ4 |
| 3.2.1, 3.2.2 | N-BaIoT added as preferred network benchmark (NSL-KDD fallback); datasets table updated |
| 3.2.3 | Label-flip source class drawn from classes the attacker holds; stealthy attack marked stretch goal |
| 3.3.1 | "Abstention and calibration" metrics replace the old unknown-class metric |
| 3.4.3 | Abstention threshold set for a target benign FPR; no guarantee claimed |
| 3.4.7, 3.4.9 | Grid, analysis and work plan aligned with RQ1 to RQ4 |
| 3.5, 3.6 | Summary rewritten; pilot findings relabelled to the new hypotheses |
| References | Kang et al. (2024) added (arXiv record opened and checked) |

## What I did not change
Title (decision pending with your supervisor), pilot numbers, threat model (apart from the stealth wording), statistics section, cut order.

## Still open (yours)
1. Supervisor name.
2. Whether the title should gain a subtitle such as "Attribution under Heterogeneity and Behaviour Change".
3. The documented literature search, which must happen before you claim novelty.
4. N-BaIoT download and size check (week 1 of the project).
5. Nothing in v3 beyond the pilot has been run; RQ3 (abstention) and RQ4 (mitigation) are plans.
