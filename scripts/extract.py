"""Extract MFCC summary features for one parquet shard and one frontend into a new .npz (refuses to overwrite)."""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import us8k  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shard")
    ap.add_argument("frontend", choices=["log", "pcen"])
    ap.add_argument("out")
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f"refusing to overwrite {a.out}")
    meta = us8k.read_shard_meta(a.shard)
    feats, names = [], []
    for name, y, sr in us8k.iter_shard_audio(a.shard):
        feats.append(us8k.summarize(us8k.mel_frames(us8k.load_mono(y, sr), a.frontend)))
        names.append(name)
    assert names == meta.slice_file_name.tolist()
    with open(a.out, "xb") as f:
        np.savez(f, X=np.vstack(feats), name=np.array(names), fsID=meta.fsID.to_numpy(), salience=meta.salience.to_numpy(),
                 fold=meta.fold.to_numpy(), classID=meta.classID.to_numpy())
    print(f"{len(names)} slices, {feats[0].shape[0]} dims -> {a.out}")


if __name__ == "__main__":
    main()
