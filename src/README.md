# src

- `us8k.py`: reads UrbanSound8K parquet shards and computes MFCC summary statistics with a log or PCEN front end.
- `analysis.py`: fold-wise classifier fits, accuracies, McNemar and the cluster bootstrap.

Imported by `scripts/`; run the tests with `environment/.venv/bin/python -m pytest -q tests` from the package folder.
