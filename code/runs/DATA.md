# Raw update files (not in Git)

The 627 `.npz` files under `code/runs/logs_*` (about 9 GB) hold the per-round client update matrices (rounds x clients x 18,378 parameters, float16). They are too large for GitHub and are hosted separately.

- Download: **[Google Drive link to be added]**
- Integrity: `data_manifest.csv` lists every file's path, size and SHA-256. After downloading, place the files at the listed paths and verify with:

```
python -c "import csv,hashlib,pathlib; bad=[r['path'] for r in csv.DictReader(open('code/runs/data_manifest.csv')) if hashlib.sha256(pathlib.Path(r['path']).read_bytes()).hexdigest()!=r['sha256']]; print('mismatches:',bad)"
```

- Regeneration: every file can be produced again with the scripts in `code/` (`logs3.py` for the grid and sweeps, `closed_loop2.py` for the closed loop, `overnight.py` for the resumable batch). A single 20-client run takes about 5 CPU-minutes.
- The CSV and JSON run logs next to each `.npz` are in Git and are enough to reproduce the feature-based analyses without the raw updates; the raw updates are needed only for the offline feature experiment (`feature_exp.py`), the detector audit tool and the Fashion-MNIST transfer test.
