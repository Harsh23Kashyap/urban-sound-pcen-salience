"""Compare the clean rerun (results/rerun-1/) with the sealed run (results/extension/) and write results/rerun.json.

Rules from PROTOCOL.md, Rerun tolerance: the primary difference within 0.5 points and the same verdict.
Every other field in results.json is compared exactly (both runs are seeded and deterministic on one
machine), and every feature array is compared element by element. Does not import src/ or scripts/.
"""
import glob
import hashlib
import json
import os

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(PKG, "results", "extension")
B = os.path.join(PKG, "results", "rerun-1")
PRIMARY_TOL = 0.005
EXACT_TOL = 1e-12


def leaves(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from leaves(v, f"{path}/{k}")
    elif isinstance(o, list) and all(isinstance(x, (int, float)) for x in o):
        for i, v in enumerate(o):
            yield f"{path}/{i}", v
    else:
        yield path, o


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    ra, rb = json.load(open(os.path.join(A, "results.json"))), json.load(open(os.path.join(B, "results.json")))
    la, lb = dict(leaves(ra)), dict(leaves(rb))
    compared, diffs = [], []
    for k in sorted(set(la) | set(lb)):
        compared.append(f"results.json#{k}")
        va, vb = la.get(k), lb.get(k)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
            tol = PRIMARY_TOL if k == "/primary/diff" else EXACT_TOL * max(1.0, abs(va))
            if abs(va - vb) > tol:
                diffs.append({"field": k, "sealed": va, "rerun": vb})
        elif va != vb:
            diffs.append({"field": k, "sealed": va, "rerun": vb})
    names_a = sorted(os.path.basename(p) for p in glob.glob(os.path.join(A, "features-*.npz")))
    names_b = sorted(os.path.basename(p) for p in glob.glob(os.path.join(B, "features-*.npz")))
    if names_a != names_b:
        diffs.append({"field": "feature file list", "sealed": names_a, "rerun": names_b})
    for n in sorted(set(names_a) & set(names_b)):
        za, zb = np.load(os.path.join(A, n)), np.load(os.path.join(B, n))
        for key in za.files:
            compared.append(f"{n}#{key}")
            if key not in zb.files or not np.array_equal(za[key], zb[key]):
                diffs.append({"field": f"{n}#{key}", "sealed": "array", "rerun": "differs"})
    rec = {"label": "clean rerun",
           "environment": ("same locked environment/.venv (uv.lock, no rebuild); PYTHONDONTWRITEBYTECODE=1, python -B, "
                           "PYTHONPYCACHEPREFIX and NUMBA_CACHE_DIR pointed at fresh empty directories under private/tmp; "
                           "shards re-read from the shared cache and re-checked against environment/shards.json sha256"),
           "commands": ["cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 "
                        "PYTHONPYCACHEPREFIX=<pkg>/private/tmp/pycprefix NUMBA_CACHE_DIR=<pkg>/private/tmp/numba python3 -m prt heavy -- "
                        "<pkg>/environment/.venv/bin/python -B <pkg>/scripts/rerun_clean.py",
                        "<pkg>/environment/.venv/bin/python -B <pkg>/validate/compare_rerun.py"],
           "runs": {"sealed": "results/extension/results.json", "rerun": "results/rerun-1/results.json"},
           "hashes": {"sealed": sha(os.path.join(A, "results.json")), "rerun": sha(os.path.join(B, "results.json"))},
           "methods_rerun": ["svm_rbf/log", "svm_rbf/pcen", "random_forest/log", "random_forest/pcen",
                             "feature extraction, both front ends, 8 shards", "cluster bootstrap", "McNemar"],
           "compared": compared, "excluded_fields": ["receipt timings and stdout paths (receipts are not compared)"],
           "tolerances": {"results.json#/primary/diff": PRIMARY_TOL, "results.json#/primary/verdict": "exact",
                          "other results.json fields": "exact (relative 1e-12)", "feature arrays": "exact"},
           "matched": not diffs, "differences": diffs}
    out = os.path.join(PKG, "results", "rerun.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched {rec['matched']}; {len(compared)} fields compared; {len(diffs)} differences")


if __name__ == "__main__":
    main()
