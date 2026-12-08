# Environment

Python 3.12 with uv. Every pin is in `pyproject.toml`, `uv.lock` and `requirements.lock.txt` (the same set exported with hashes).

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Data: the Hugging Face mirror of UrbanSound8K, `danavery/urbansound8K` at revision `8aa9177a0c5a6949ee4ee4b7fcabb01dfd4ae466`, 16 parquet shards. `shards.json` gives each file name, size and LFS sha256. The scripts read shards from a shared cache folder, `cache/datasets/urbansound8K-hf-8aa9177a/`, two levels above the package. To use another machine, change `CACHE` in `scripts/baseline_dev.py` and `scripts/run_extension.py`. The development shard has to be downloaded by hand:

```
curl -L -o train-00011-of-00016-79d186503a26671b.parquet \
  https://huggingface.co/datasets/danavery/urbansound8K/resolve/8aa9177a0c5a6949ee4ee4b7fcabb01dfd4ae466/data/train-00011-of-00016-79d186503a26671b.parquet
shasum -a 256 train-00011-of-00016-79d186503a26671b.parquet   # f9bee19e8fdaee4e505ad7bc8a5ba7c1dce10aa154f4b66f2d04bb8b4d2992d8
```

The sealed runner downloads its evaluation shards itself and checks each sha256. The dataset license is CC BY-NC 4.0.
