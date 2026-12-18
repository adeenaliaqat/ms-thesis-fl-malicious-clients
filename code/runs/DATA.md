# Raw update files (not in Git)

The 627 `.npz` files under `code/runs/logs/logs_*` (about 9 GB) hold the per-round client update matrices (rounds x clients x 18,378 parameters, float16). They are too large for GitHub and are hosted separately.

- Download: <https://drive.google.com/drive/folders/18QGJYQZi5oy5ICSIm3Ow7oDRhbHPovQA> (folder `ms-thesis-fl-raw-updates`, view only). Download the six folders `logs_grid`, `logs_fmnist`, `logs_strength`, `logs_samples`, `logs_fedsize` and `logs_large` and place them in `code/runs/logs/`, so that for example `code/runs/logs/logs_grid/mnist_a0.1_f0.1_alternate_s0.npz` exists. The folders also hold the CSV and JSON files that are already in Git; overwriting them is harmless.
- Integrity: `data_manifest.csv` lists every file's path, size and SHA-256. After downloading, place the files at the listed paths and verify with:

```
python -c "import csv,hashlib,pathlib; bad=[r['path'] for r in csv.DictReader(open('code/runs/data_manifest.csv')) if hashlib.sha256(pathlib.Path(r['path']).read_bytes()).hexdigest()!=r['sha256']]; print('mismatches:',bad)"
```

- Regeneration: every file can be produced again with the scripts in `code/` (`experiments/study/logs3.py` for the grid and sweeps, `experiments/study/closed_loop2.py` for the closed loop, `experiments/study/overnight.py` for the resumable batch). A single 20-client run takes about 5 CPU-minutes.
- The CSV and JSON run logs next to each `.npz` are in Git and are enough to reproduce the feature-based analyses without the raw updates; the raw updates are needed only for the offline feature experiment (`analysis/offline/feature_exp.py`), the detector audit tool and the Fashion-MNIST transfer test.
