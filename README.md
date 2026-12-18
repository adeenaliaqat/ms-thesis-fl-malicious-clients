# A Federated Learning Framework for Multi-Class Detection and Classification of Malicious Clients in Distributed Networks

MS Data Science thesis synopsis and research code (Adeena Ali, 70189155, The University of Lahore; supervisor Mubashar Siddique).

**Question.** In federated learning the server sees only model updates. Can it say *which kind of attack* a client is performing, how often does it wrongly accuse honest clients with unusual data ("bad versus different"), what happens when attackers switch strategy, and can calibrated abstention control the false accusations?

This repository holds the synopsis, a simulator, the experiments and their results, a prototype detector that audits logged updates, and the defence material. Everything is a simulation study at laptop scale; the network-traffic benchmark (N-BaIoT) is planned, not run.

## Quick start

```
pip install -r requirements.txt
python run.py check       # Python and packages
python run.py test        # attack-library unit checks, no data needed
python run.py simulate    # tiny federated simulation, about 10 s
python run.py analysis    # re-run closed-loop and grid analyses from the CSV/JSON logs in Git
python run.py demo        # train and audit the detector (needs the raw .npz files, see below)
```

Tested with Python 3.11, CPU-only PyTorch. No GPU is needed. A 20-client, 20-round simulation takes about 5 CPU-minutes; `python run.py simulate` uses a much smaller setting.

## Layout

| Path | Contents |
|---|---|
| `docs/` | Synopsis: `MS_Thesis_Synopsis.docx` (final), `.pdf`, `.html`; the supervisor roadmap |
| `defence/` | Slides, preparation notes, study guide |
| `notes/` | Result notes for each experiment, `PROJECT_LOG.md` (decisions and status) |
| `literature/` | Search log, candidate lists, related-work summary |
| `code/fl/` | Simulator package: data partitioning, model, attacks, features, FedAvg loop |
| `code/experiments/` | Scripts that generate runs: pilots, closed loop, grid and sweeps (`logs3.py`), overnight queue |
| `code/analysis/` | Analysis and statistics scripts and the offline experiments |
| `code/detector/` | Prototype detector: `detector.py` (train, audit), checks and stress tests; see its README |
| `code/tests/` | Unit checks for the attack library |
| `code/tools/` | Literature search and verification, synopsis PDF build, slide build |
| `code/runs/` | Run logs (CSV/JSON in Git) and result tables; raw updates are not in Git |
| `run.py` | Single entry point (above) |

## Data

The 627 raw update files (`.npz`, about 9 GB) are not in Git. See `code/runs/DATA.md` for the download link, checksums (`data_manifest.csv`) and how to regenerate them. The CSV and JSON logs next to them are in Git and are enough for the feature-based analyses.

## Reproducing the main results

| Result | How |
|---|---|
| Attack unit checks | `python run.py test` |
| Closed-loop mitigation, 18 seeds | `python run.py analysis` (`closed_results.md`) |
| Full MNIST grid, 15 seeds | `python run.py analysis` (`grid_results.md`) |
| All analyses | `python code/analysis/run_all_analysis.py runs/analysis_all` from inside `code/` |
| Detector audit | `python run.py demo` |
| Peer features, held-out attack types, significance | `code/analysis/feature_exp.py`, `heldout_type.py`, `significance_final.py` (need the raw files) |

Reported numbers and their sources: `notes/overnight_results.md`, `notes/significance_holm_results.md`, `notes/heldout_attack_type_results.md`.

## Status and limits

Simulation only; one small CNN (18,378 parameters), four author-designed attack types, 20 clients; novelty is stated as "to our knowledge" pending a search of the paywalled databases. The detector is a research prototype that flags clients for human review and never blocks anyone.

## Licence

Not yet chosen.
