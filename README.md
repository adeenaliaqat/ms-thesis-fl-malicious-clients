# A Federated Learning Framework for Multi-Class Detection and Classification of Malicious Clients in Distributed Networks

MS Data Science thesis synopsis and research code (Adeena Ali, 70189155, The University of Lahore; supervisor Dr. Mubbashar Saddique). Version 0.1.0 (see `CHANGELOG.md`; `src/version.py`).

**Question.** In federated learning the server sees only model updates. Can it say *which kind of attack* a client is performing, how often does it wrongly accuse honest clients with unusual data ("bad versus different"), what happens when attackers switch strategy, and can calibrated abstention control the false accusations?

This repository holds the synopsis, a simulator, the experiments and their results, a prototype detector that audits logged updates, and the defence material. Everything is a simulation study at laptop scale; the network-traffic benchmark (N-BaIoT) is planned, not run.

## Quick start

```
pip install -r requirements.txt
python run.py check       # Python and packages
python run.py test        # attack-library unit checks, no data needed
python run.py simulate    # tiny federated simulation, about 10 s
python run.py analysis    # re-run closed-loop and grid analyses from the CSV/JSON logs in Git
python run.py demo        # train and audit the detector (needs the raw .npz files, see Data)
python run.py version
```

Tested with Python 3.11, CPU-only PyTorch. No GPU is needed. A 20-client, 20-round simulation takes about 5 CPU-minutes; `python run.py simulate` uses a much smaller setting.

## Layout

```
README.md  LICENSE  CHANGELOG.md  CITATION.cff  run.py  requirements.txt
src/                 source code
  version.py
  fl/                simulator package: data partitioning, model, attacks, features, FedAvg loop
  experiments/       scripts that generate runs
    pilots/            early open-loop and closed-loop pilots
    study/             large study: generate_runs.py, closed_loop_study.py, batch_queue.py
  analysis/          analysis and statistics
    pilots/            analysis of the early pilots
    study/             large-study pipeline: *_results.py, run_all.py
    offline/           offline experiments on saved logs (abstention, persistence, transfer, peer features, held-out types, significance)
  detector/          prototype detector (train, audit), audit check, stress test; see its README
tests/               unit checks for the attack library
tools/               helper scripts that are not part of the study
  literature/        literature search and citation checks
  documents/         synopsis PDF/HTML build, slide build
data/                raw run logs (data/logs) and caches; see data/DATA.md
results/             result tables and figures
  study/             final large-study tables (the numbers quoted in the synopsis)
  pilots/            early pilot tables and figures
  offline/           offline experiment outputs (abstention, persistence, transfer, change detection)
  detector/          detector audit reports
  overnight/         batch queue status and per-job logs
docs/
  synopsis/          the synopsis (docx, pdf, html)
  roadmap/           supervisor roadmap
  literature/        search log, candidate lists, related-work summary
  defence/           slides, preparation notes, study guide, concepts and FAQ
  notes/             results/ (one note per experiment), design/ (how the idea developed), PROJECT_LOG.md
  index.md           what is where in docs/
```

## Data

The 627 raw update files (`.npz`, about 9 GB) are not in Git. See `data/DATA.md` for the download link, checksums (`data/data_manifest.csv`) and how to regenerate them. The CSV and JSON logs next to them are in Git and are enough for the feature-based analyses.

## Reproducing the main results

| Result | How |
|---|---|
| Attack unit checks | `python run.py test` |
| Closed-loop mitigation, 18 seeds | `python run.py analysis` (`closed_results.md`) |
| Full MNIST grid, 15 seeds | `python run.py analysis` (`grid_results.md`) |
| All study analyses | `python src/analysis/study/run_all.py results/analysis_all` |
| Detector audit | `python run.py demo` |
| Peer features, held-out attack types, significance | `src/analysis/offline/peer_features.py`, `heldout_attack_type.py`, `significance_holm.py` (need the raw files) |

Reported numbers and their sources: `docs/notes/results/overnight_results.md`, `docs/notes/results/significance_holm_results.md`, `docs/notes/results/heldout_attack_type_results.md`. Result files keep the names the scripts gave them (for example `tests5to8_*` comes from `persistence_threshold_tests.py`).

## Status and limits

Simulation only; one small CNN (18,378 parameters), four author-designed attack types, 20 clients; novelty is stated as "to our knowledge" pending a search of the paywalled databases. The detector is a research prototype that flags clients for human review and never blocks anyone.

## Licence

MIT (see `LICENSE`), covering the code and documents in this repository. The MNIST and Fashion-MNIST datasets are downloaded from their own sources and keep their own terms; the raw run files in `data/` are derived outputs of this code.
