# Synopsis review: is it good, and is the research gap justified?

Reviewed: `docs/MS_Thesis_Synopsis.docx` and `docs/Roadmap_Literature_Review_Research_Gap.docx`.
This is my honest reading, written so you can fix weak points before the defence. I have not checked the cited papers myself; I only checked the documents for internal consistency.

## Verdict

**Good synopsis, defensible gap, but the novelty claim is not yet proven and a few weak points need answers ready.**

- Structure, research questions, testable hypotheses, metrics, statistics and threats to validity are strong for an MS synopsis. It is also honest (preprints labelled, unread papers admitted).
- The gap is **real but narrow**. It is a gap in *evaluation and combination* (attack-type attribution + switching attackers + non-IID + image and network data), not a gap of a missing technique. Examiners often call this "incremental", so frame the contribution correctly (see below).

## Is the research gap justified?

| Claim in Section 2.10 | Support | Strength |
|---|---|---|
| (a) Few methods attribute attack type per client; closest is rule-based and assumes persistent attackers | MUD-HoG (4 client groups, persistent attackers); others are binary | Good, if MUD-HoG is read in full (roadmap says it was) |
| (b) Behaviour change is future work in the two nearest papers, otherwise binary evasion | Gupta et al. 2022 and Ma et al. 2025 future-work lists; Xie et al. 2023 | Good, but **quote the exact future-work sentences** so you can show them |
| (c) No common client-level per-class protocol; benign FPR under-reported | Metrics table across papers | Moderate: it is a fair observation, but "defining a protocol" alone is a weak contribution |
| (d) Little evidence across image and network data under one protocol | Ma et al. use both; most others image only | Moderate-weak: the network part is NSL-KDD with simulated clients |
| "This exact combination has not been reported" | Searches so far only | **Unproven.** The systematic search is not done |

What makes the gap hold: two published papers name switching as open, and the one study that tests it (Xie et al.) looks at evasion, not attribution.

## Weak points an examiner can attack (prepare answers)

1. **Novelty is a combination.** Fix: state the primary contribution as the *empirical finding* about how history design (single, cumulative, decayed) affects attribution after an attack switch, with a reproducible protocol. Do not sell it as a new defence.
2. **Systematic search not done, and key papers only skimmed.** TMRGNN (closest temporal work) was read at abstract level only; Fed-ADR and Rohan et al. are preprints/unretrieved. Before the defence: finish the search (4 query strings in the roadmap, Section 12), read TMRGNN's abstract and method, and be ready to say "I searched X, found Y, none attribute types under switching" with counts.
3. **Easy classes may give near-perfect scores.** Sign flip, additive noise and label flip differ strongly in simple features (cosine, norm). RQ1 may hit a ceiling. The hard cases are label flip vs benign under strong non-IID (alpha 0.1) and switching. Say this yourself and point to alpha 0.1 and switching as where the thesis is tested.
4. **Ground-truth labels can be wrong.** A label-flipping client whose skewed data lacks the source class has no real effect, but is labelled as an attacker. State how you handle it (for example record the effective number of flipped samples and filter or report separately).
5. **Supervised attributor needs labelled attack examples from your own simulator.** A real server does not have them. Answer: it is an offline-trained detector for operators who can simulate known attack types; the unknown class and the open-set test (hold out one attack) address unseen attacks; train on S0/S1, test on S2 checks generalisation.
6. **Offline-to-closed-loop shift.** Training logs come from runs without mitigation; in closed loop the distribution changes. The synopsis already plans a closed-loop test; say it is a smaller set and a limitation.
7. **"Distributed networks" in the title vs NSL-KDD.** NSL-KDD is old and clients are simulated. Answer: it is a lightweight, comparable benchmark (Ma et al. use it) that tests whether findings transfer; claims are limited to that.
8. **Attacker share only 10-30%.** Prior work uses up to 47.5%. Answer: justified by Shejwalkar et al. (2022) on realistic attacker fractions; say you can extend if time permits.
9. **Feasibility.** 27 configurations x 10 seeds on MNIST alone is 270 FL runs on a CPU. The week-1 timing run decides the real size. Do not promise numbers before timing; be ready to cut seeds or grid cells and say which.
10. **Wording/format gaps.** Title block still has placeholders ([Name], [Number], [Supervisor], etc.). Roadmap dated 15 Dec 2026; check all dates and DOIs. Roadmap flags some DOIs as "to resolve" (Shejwalkar IEEE DOI, N-BaIoT).

## Quick fixes to the document (small, do these first)

- [ ] Fill the title block placeholders.
- [ ] Add a one-sentence **contribution statement** in 1.5 or 2.10 ("primary contribution: ...").
- [ ] In 2.10 add one line saying the novelty claim is limited to the searches performed, and list the databases and dates once the search is done.
- [ ] Quote the two future-work sentences (Gupta; Ma) in 2.6 or a footnote.
- [ ] Add one sentence in 3.2.3 on handling label-flip clients with no effective flipped samples.
- [ ] Re-verify every DOI in the reference list against the publisher page.

## What I would not change

The RQs/hypotheses (H1-H3 are falsifiable, and a negative result is acceptable), the run-level statistics with Holm correction, the cut order if time is short, and the honest delimitations.
