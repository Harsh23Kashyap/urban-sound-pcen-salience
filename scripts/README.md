# scripts

- `extract.py <shard> <log|pcen> <out.npz>`: features for one shard; refuses to overwrite.
- `baseline_dev.py`: baseline on the development shard.
- `power_check.py`: design effect and minimum detectable effect.
- `run_extension.py`: the sealed run, writes results/extension/. Sealed in results/freeze.json; do not edit.
- `rerun_clean.py`: the same runner, output in results/rerun-1/.

Run with `environment/.venv/bin/python scripts/<name>.py` from the package folder. The sealed runner holds absolute paths to the toolkit and the shard cache of the machine it ran on.
