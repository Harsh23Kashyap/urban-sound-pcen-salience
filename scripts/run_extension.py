"""Sealed evaluation: PCEN vs log-mel MFCC summaries, SVM-RBF, background slices of the evaluation cohort. Do not run before the seal."""
import hashlib
import json
import os
import sys
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import analysis  # noqa: E402
import us8k  # noqa: E402
from prt import integrity  # noqa: E402

CACHE = "../../cache/datasets/urbansound8K-hf-8aa9177a"
REPO = "https://huggingface.co/datasets/danavery/urbansound8K/resolve/8aa9177a0c5a6949ee4ee4b7fcabb01dfd4ae466/data/"
SHARDS = json.load(open(os.path.join(PKG, "environment", "shards.json")))
OUT = os.path.join(PKG, "results", "extension")
N_BG_REQUIRED = 1281
SEED = 0


def fetch(entry):
    path = os.path.join(CACHE, entry["file"])
    if not os.path.exists(path):
        tmp = path + ".part"
        urllib.request.urlretrieve(REPO + entry["file"], tmp)
        os.replace(tmp, path)
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    if h.hexdigest() != entry["sha256"]:
        sys.exit(f"sha256 mismatch for {entry['file']}")
    return path


def main():
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    os.makedirs(OUT, exist_ok=False)
    progress = os.path.join(OUT, "progress.jsonl")
    bg_counts, paths = [], []
    for i in analysis.cohort_order():
        path = fetch(SHARDS[i])
        paths.append(path)
        bg_counts.append(int((us8k.read_shard_meta(path).salience == 2).sum()))
        integrity.append_progress(progress, {"shard": i, "bg": bg_counts[-1]})
        if analysis.take_until(bg_counts, N_BG_REQUIRED):
            break
    else:
        integrity.append_progress(progress, {"note": "cohort below N_BG_REQUIRED after all shards; analysis continues and is labelled underpowered"})
    feats = {}
    for frontend in ("log", "pcen"):
        parts = []
        for path in paths:
            npz = os.path.join(OUT, f"features-{frontend}-{os.path.basename(path)[:11]}.npz")
            rec = integrity.run_with_receipt([sys.executable, os.path.join(HERE, "extract.py"), path, frontend, npz],
                                             npz.replace(".npz", ".receipt.json.gz"), timeout=6000, inputs=[path])
            if rec["returncode"] != 0:
                sys.exit(f"extraction failed: {npz}")
            parts.append(np.load(npz))
        feats[frontend] = {k: np.concatenate([p[k] for p in parts]) for k in parts[0].files}
    base = feats["log"]
    assert np.array_equal(base["name"], feats["pcen"]["name"])
    y, folds, sal, fs = base["classID"], base["fold"], base["salience"], base["fsID"]
    results = {"n_slices": int(len(y)), "n_bg": int((sal == 2).sum()), "n_fg": int((sal == 1).sum()),
               "n_bg_recordings": int(len(np.unique(fs[sal == 2]))), "shards": [os.path.basename(p) for p in paths], "models": {}}
    ok = {}
    for model in ("svm_rbf", "random_forest"):
        for frontend in ("log", "pcen"):
            pred = us8k.fold_cv_predict(feats[frontend]["X"], y, folds, lambda m=model: us8k.classifiers(SEED)[m])
            ok[(model, frontend)] = pred == y
            results["models"][f"{model}/{frontend}"] = {
                "mean_fold_accuracy": us8k.mean_fold_accuracy(y, pred, folds),
                "fg_accuracy": float(ok[(model, frontend)][sal == 1].mean()),
                "bg_accuracy": float(ok[(model, frontend)][sal == 2].mean())}
            integrity.append_progress(progress, {"model": model, "frontend": frontend, **results["models"][f"{model}/{frontend}"]})
    bg, fg = sal == 2, sal == 1
    new, old = ok[("svm_rbf", "pcen")], ok[("svm_rbf", "log")]
    d, lo, hi = analysis.cluster_bootstrap_diff(new[bg], old[bg], fs[bg])
    mc = dict(zip(["pcen_only", "log_only", "p"], us8k.mcnemar_exact(old[bg], new[bg])))
    discordant = mc["pcen_only"] + mc["log_only"]
    v = analysis.verdict(d, lo, hi) if discordant >= analysis.DISCORDANT_FLOOR else "inconclusive"
    results["primary"] = {"endpoint": "SVM BG accuracy, PCEN minus log", "diff": d, "ci95": [lo, hi], "mcnemar": mc,
                          "discordant": discordant, "verdict": v, "underpowered": results["n_bg"] < N_BG_REQUIRED}
    dfg, lofg, hifg = analysis.cluster_bootstrap_diff(new[fg], old[fg], fs[fg])
    results["mechanism_check"] = {"fg_diff": dfg, "fg_ci95": [lofg, hifg], "bg_minus_fg_gain": d - dfg,
                                  "passes": bool(d - dfg > 0)}
    rd, rlo, rhi = analysis.cluster_bootstrap_diff(ok[("random_forest", "pcen")][bg], ok[("random_forest", "log")][bg], fs[bg])
    results["secondary_rf_bg"] = {"diff": rd, "ci95": [rlo, rhi]}
    with integrity.open_new(os.path.join(OUT, "results.json")) as f:
        json.dump(results, f, indent=1)
    print(json.dumps(results["primary"], indent=1))


if __name__ == "__main__":
    main()
