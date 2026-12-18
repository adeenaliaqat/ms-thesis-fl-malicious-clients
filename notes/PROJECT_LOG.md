# Thesis tracker

Title: A Federated Learning Framework for Multi-Class Detection and Classification of Malicious Clients in Distributed Networks
Student: Adeena Ali, 70189155 | Supervisor: to be confirmed

| Folder | Contents |
|---|---|
| `docs/` | Original synopsis and roadmap, and **`MS_Thesis_Synopsis_v8.docx`** (current), earlier versions kept |
| `notes/` | `questions_answered.md` (study notes), `idea_v3.md` (core idea), `v3_changes.md`, `v2_changes.md`, `synopsis_review.md` |
| `defence/` | `defence_prep.md` (pitch, 31 Q&A, 7-day plan) |
| `literature/` | `search_log.md` (template, to be filled) |
| `code/` | FL simulator, attack library with unit checks, feature logger, pilot scripts; `runs/results/pilot_results` tables and figure |

## Status

- [x] Synopsis and roadmap read; review written
- [x] Defence Q&A drafted (incl. pilot questions)
- [x] v2 synopsis: title block, contribution statement, nature of the gap, threat model, label-flip validity, difficulty ladder, pilot section 3.6
- [x] Pilot run (20 runs) and analysed; attack unit checks pass
- [x] Round 2 improvements in v2: RQ5 (mitigation), RQ6 (identifiability), reworded H2, new H4/H5, stealthy attack, baseline B4, trade-off analysis, N-BaIoT planned
- [ ] Week-1 check: can N-BaIoT be downloaded and processed on this laptop?
- [ ] Supervisor name
- [ ] Systematic literature search logged
- [ ] Read TMRGNN, MUD-HoG, Ma et al. future-work sections (quote them)
- [ ] Decide whether to reword H2 (pilot does not support it as written)
- [ ] Update abstract with one line about the pilot (optional)
- [ ] Defence slides, mock defence

## Decisions log

- 2026-12-17: Coding was paused, then a small pilot was approved to give real feasibility numbers and own findings.
- 2026-12-17: Pilot finding: label-flip with a fixed source class is ineffective for most attackers at alpha 0.1; main study will pick the source class per attacker.


- 2026-12-17: Idea v3 approved (identifiability + calibrated abstention + utility; 4 RQs; N-BaIoT preferred with NSL-KDD fallback; stealthy attack as stretch). Synopsis rewritten as v3.
- 2026-12-17: Closed-loop pilot run (18 runs). Result: binary and class-aware both match the oracle (0.936); attribution gave NO accuracy gain over binary; median worst (0.789). Idea reworked: do not claim accuracy benefit; compare false exclusions and targeted harm. Synopsis v4 written (docs/MS_Thesis_Synopsis_v4.docx); details in 
otes/closed_loop_results.md.

- 2026-12-17: Experiment 2 (harder attacks, soft-binary control, 4 seeds, alpha 0.1 and 100) finished. Class-aware +0.019 over hard binary, +0.011 over soft binary (4/4 seeds, not tested); soft response explains about half. Every detector flags 12-14% of honest client-rounds at alpha 0.1 (core finding). Earlier '0% honest excluded' claim was a metric error, corrected. Synopsis v5 written (docs/MS_Thesis_Synopsis_v5.docx); see 
otes/exp2_results.md.

- 2026-12-17: Calibrated abstention pilot (offline, 4 folds). Abstention cut honest-accused 9.4% to 5.4% for about 9 points recall at alpha 0.1; cost falls on label flip (55% caught); unknown option does not catch withheld label flip (92% silently benign). Synopsis v6 written (docs/MS_Thesis_Synopsis_v6.docx); see 
otes/abstention_results.md.

- 2026-12-17: Decision: the claim 'attribution improves the global model' is dropped; mitigation is an exploratory analysis; core = identifiability, switching, false-accusation control. Detector cost measured (Test 5). Synopsis v7 (docs/MS_Thesis_Synopsis_v7.docx) adds Section 1.7 (origin, five tests, Level 1 scope) and a crypto paragraph. Study notes: 
otes/questions_answered.md.



## Overnight batch (started 2026-12-17 23:43)
- Runner: `code/overnight.py` (resumable; re-run it to continue). Status: `code/runs/overnight/status.txt`. Per-job logs: `code/runs/overnight/logs/`.
- 1,006 jobs, 6 workers, stops launching at 12.5 h (about noon). Tiers: 1 large scale (40 clients, 40 rounds), 2 closed-loop x 7 conditions x 3 alphas x 10 seeds (`runs/logs/closed3`), 3 MNIST grid + Fashion-MNIST seeds 0-4 (`runs/logs/logs_grid`, `runs/logs/logs_fmnist`), 4 attack-strength sweep (`runs/logs/logs_strength`), 5 samples-per-client sweep (`runs/logs/logs_samples`), 6 federation-size sweep (`runs/logs/logs_fedsize`), 7-10 extra seeds. Raw updates are saved as `.npz` next to each log.
- Morning to-do: read status; write analysis for tiers 1-6 (new scripts needed for closed3, grid, fmnist, strength, samples, fedsize); re-run `tests5to8.py`, `transfer_tests.py`, `change_detection_test.py` on the larger data; update synopsis (v8) and defence prep with all results including nulls.
- Offline results already in hand: `notes/results/offline_tests_results.md`.


- 2026-12-18: Overnight batch finished (1,006/1,006 jobs, 0 failed). Results: 
otes/overnight_results.md; analysis folders code/runs/results/analysis_final and code/runs/results/analysis_final_v2 (corrected macro-F1). Synopsis v8 written (docs/MS_Thesis_Synopsis_v8.docx). Key corrections: soft-binary 'half the gain' claim was wrong; class-aware gain is +0.008 (18 seeds); grid macro-F1 artifact fixed.

