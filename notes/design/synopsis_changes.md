# Synopsis changes

Chronological record of how the synopsis changed. First round, then second round.

## Round 1

| Where | Change | Why |
|---|---|---|
| Title block | Name, registration number, department and university filled; supervisor left as "to be confirmed" | Placeholders |
| 1.5 | New "Contribution" paragraph: primary contribution is empirical (history design under switching) plus a reproducible client-level protocol; explicitly not a new defence | Examiners call combination gaps incremental; state the contribution precisely |
| 1.6 | One sentence pointing to Section 3.6 | Navigation |
| 2.10 | New "Nature of the gap" paragraph: an evaluation and combination gap, novelty limited to the documented searches | Honest, defensible novelty claim |
| 3.1.1 (new) | Threat model and assumptions | Synopsis had delimitations but no explicit threat model |
| 3.2.3 | "Validity of label-flip ground truth" | Pilot showed most label-flip rounds can be ineffective under strong skew |
| 3.4.7 | "Expected difficulty and ceiling effects" ladder | Pilot confirmed a ceiling at near-IID |
| 3.6 (new) | Preliminary pilot study: setup, feasibility timing, Table 3.1, Figure 3.1, four findings, limits | Own evidence for a proposal defence |

Pilot numbers come from `results/pilot_results/` (pilot_table.csv, pilot_delay.csv, pilot_labelflip_effect.csv, pilot_table_effective_labelflip_only.csv, pilot_switch_f1.png). Reproduce with `python open_loop_pilot.py` then `python open_loop_pilot_analysis.py` and `python label_flip_sensitivity.py` in `src/` (about 26 minutes on this laptop).


## Round 2 changes (improved framing)

| Where | Change | Why |
|---|---|---|
| Abstract | One sentence on pilot findings and on the mitigation and identifiability questions | Own evidence visible up front |
| 1.3 | New RQ5 (does acting on attribution help) and RQ6 (which attacks are attributable) | Justifies the multi-class part of the title; turns the pilot's label-flip finding into a research question |
| 1.3 | H2 reworded to a trade-off along the confidence-threshold curve; new H4 (mitigation) and H5 (heterogeneity and label-flip confusion) | Pilot did not support the old H2 |
| 1.4 | Two new objectives; scope sentence adding one stealthy attack | Match the new RQs; avoid easy-attack ceiling |
| 1.5 | Contribution paragraph extended | Same |
| 3.1.1 | Threat model: limited collusion allowed only for the stealthy extension | Consistency |
| 3.2.1 | Planned N-BaIoT refinement (nine real IoT devices, UCI dataset 442), NSL-KDD fallback | Stronger "distributed networks" support; availability still to be checked in week 1 |
| 3.2.3 | Stealthy attack (after Baruch et al. 2019), planned after the core attacks work | Hard-attack coverage |
| 3.4.6 | Baseline B4 (binary detect-and-exclude), threshold-rule reference, optional MUD-HoG code run | Fair baselines; isolates value of attack type |
| 3.4.7 | Trade-off curve and identifiability analysis; closed-loop comparison design | RQ5, RQ6, H2, H4, H5 |
| 3.4.9 | Work plan weeks 1, 6 and 8 updated | Consistency |
| 3.6 | Finding 4 now refers to the reworded H2 | Consistency |
| References | Baruch et al. (2019) and Meidan et al. (2018) added; Baruch arXiv record and the UCI N-BaIoT page were opened and checked | Verified sources |

Still your decisions: supervisor name; whether you are comfortable with six RQs (cut RQ6 or H5 first if the supervisor thinks it is too much); N-BaIoT only after the week-1 check.



## Round 2

v3 is a rewrite around the idea in `idea.md`. Your original synopsis and v2 are untouched in `docs/`.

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
