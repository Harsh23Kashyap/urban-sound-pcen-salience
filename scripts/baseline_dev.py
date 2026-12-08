"""Development-slice baseline: log-mel MFCC summaries, five classifiers, the dataset's own folds. Not sealed; development only."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import us8k  # noqa: E402
from prt import integrity  # noqa: E402

CACHE = "../../cache/datasets/urbansound8K-hf-8aa9177a"
DEV_SHARD = "train-00011-of-00016-79d186503a26671b.parquet"
OUT = os.path.join(PKG, "results", "baseline-dev")
SEED = 0


def main():
    os.makedirs(OUT, exist_ok=False)
    feats = os.path.join(OUT, "features-log.npz")
    shard = os.path.join(CACHE, DEV_SHARD)
    rec = integrity.run_with_receipt([sys.executable, os.path.join(HERE, "extract.py"), shard, "log", feats],
                                     os.path.join(OUT, "receipt-extract.json.gz"), timeout=3000, inputs=[shard])
    if rec["returncode"] != 0:
        sys.exit(rec["stderr"][-2000:])
    d = np.load(feats)
    X, y, folds, sal = d["X"], d["classID"], d["fold"], d["salience"]
    metrics = {"n_slices": int(len(y)), "n_fg": int(np.sum(sal == 1)), "n_bg": int(np.sum(sal == 2)), "dims": int(X.shape[1]), "classifiers": {}}
    preds = {}
    for name in us8k.classifiers(SEED):
        pred = us8k.fold_cv_predict(X, y, folds, lambda n=name: us8k.classifiers(SEED)[n])
        preds[name] = pred
        ok = pred == y
        metrics["classifiers"][name] = {
            "mean_fold_accuracy": us8k.mean_fold_accuracy(y, pred, folds),
            "pooled_accuracy": float(ok.mean()),
            "fg_accuracy": float(ok[sal == 1].mean()), "bg_accuracy": float(ok[sal == 2].mean()),
        }
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"), {"classifier": name, **metrics["classifiers"][name]})
    svm_ok, rf_ok = preds["svm_rbf"] == y, preds["random_forest"] == y
    bg = sal == 2
    metrics["svm_vs_rf_bg_discordant_fraction"] = float(np.mean(svm_ok[bg] != rf_ok[bg]))
    metrics["svm_vs_rf_mcnemar_all"] = dict(zip(["svm_only", "rf_only", "p"], us8k.mcnemar_exact(rf_ok, svm_ok)))
    with integrity.open_new(os.path.join(OUT, "metrics.json")) as f:
        json.dump(metrics, f, indent=1)
    with integrity.open_new(os.path.join(OUT, "predictions.npz"), "xb") as f:
        np.savez(f, y=y, fold=folds, salience=sal, **preds)
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
