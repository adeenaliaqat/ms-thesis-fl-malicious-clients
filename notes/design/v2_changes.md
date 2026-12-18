# What changed in MS_Thesis_Synopsis_v2.docx (original is untouched in docs/)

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

Pilot numbers come from `code/runs/results/pilot_results/` (pilot_table.csv, pilot_delay.csv, pilot_labelflip_effect.csv, pilot_table_effective_labelflip_only.csv, pilot_switch_f1.png). Reproduce with `python pilot_run.py` then `python analyze_pilot.py` and `python sens_effective_lf.py` in `code/` (about 26 minutes on this laptop).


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

