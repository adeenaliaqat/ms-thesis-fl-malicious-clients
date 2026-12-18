# Changelog

Versions follow `src/version.py`. 1.0.0 is reserved for the first working detector.

## 0.1.0 (2026-12-18)

First tagged version: research prototype and thesis synopsis.

- Federated learning simulator (`src/fl`): Dirichlet label skew, FedAvg, four attack types, three switching schedules, update features.
- Experiments: open-loop and closed-loop pilots, 1,006-run large study (grid, Fashion-MNIST, strength, samples, federation size, large scale).
- Analysis: study pipeline with corrected macro-F1, offline experiments (abstention, persistence, transfer, change detection, peer features, held-out attack types, Holm-corrected significance).
- Detector prototype (`src/detector`): train and audit on logged updates, never blocks clients; audit check and stress tests.
- Synopsis (`docs/`), defence material (`docs/defence/`), literature search and verification (`docs/literature/`).
- Entry point `run.py`; raw updates hosted on Google Drive (`data/DATA.md`).
