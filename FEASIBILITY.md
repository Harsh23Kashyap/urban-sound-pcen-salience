# Feasibility

Checked 2026-12-05 on an Apple silicon laptop with 14 cores. Every run used the CPU only.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13.
- Pins: numpy 2.2.6, scipy 1.15.3, pandas 2.3.3, pyarrow 21.0.0, scikit-learn 1.7.2, librosa 0.11.0 (with numba 0.68.1, llvmlite 0.50.0, soxr 1.2.0), soundfile 0.13.1, pytest 8.4.2. The full resolution is in environment/uv.lock (sha256 248b1c6a...d403) and environment/requirements.lock.txt.
- Install commands used: `uv lock` and `uv sync` in environment/, with the shared uv cache.

## Inputs

- UrbanSound8K, Hugging Face mirror danavery/urbansound8K, revision 8aa9177a0c5a6949ee4ee4b7fcabb01dfd4ae466, CC BY-NC 4.0. environment/shards.json lists all 16 shard sha256 values.
- Development shard: train-00011-of-00016-79d186503a26671b.parquet, 315,520,545 bytes, sha256 f9bee19e8fdaee4e505ad7bc8a5ba7c1dce10aa154f4b66f2d04bb8b4d2992d8 (matches the LFS oid). It holds 546 slices across all 10 folds: 391 foreground and 155 background, from 35 background source recordings. Shards mix folds, so one shard can support fold-grouped cross-validation.

## Preflight

- Unit tests: 6 passed, 1 skipped (the seal test, skipped before the seal), 6.3 s.
- Feature extraction, log frontend: 546 slices in 12.5 s (receipt in results/baseline-dev/). Five classifiers over 10 folds finished in under 2 minutes, wall clock, observed.
- Disk: the shared cache held 12 GB before this stage, against an 18 GB cap. The sealed run needs about 9 evaluation shards (estimate from the power check: 1281 background slices at about 155 per shard), roughly 4 GB. That brings the cache to about 16 GB, under the cap. Package data stays under 100 MB because only feature arrays are written.
