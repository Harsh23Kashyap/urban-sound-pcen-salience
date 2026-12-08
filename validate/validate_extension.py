"""Independent validator for results/extension/.

Written from the raw outputs, PROTOCOL.md and the paper's metric definitions only. It does not import
src/ or scripts/. It refits both classifiers on the saved features with the dataset's 10 folds,
recomputes every reported count and accuracy, the primary endpoint, McNemar and the cluster bootstrap,
checks identities, splits and hashes, then plants four corruptions and confirms each is rejected.

Usage: python validate/validate_extension.py [run_dir] [out_json]
"""
import copy
import glob
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, sys.argv[1] if len(sys.argv) > 1 else "results/extension")
OUT = os.path.join(PKG, sys.argv[2] if len(sys.argv) > 2 else "results/extension-validation.json")
N_BG_REQUIRED = 1281          # PROTOCOL.md, Evaluation cohort
DEV_SHARD = 11                # PROTOCOL.md, Data
BOOT_N, BOOT_SEED = 2000, 20261205
CI_TOL = 0.01                 # bootstrap bounds: a different resampling code path, so 1 point
EXACT_TOL = 1e-12
KEYS = ("name", "fsID", "salience", "fold", "classID")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def load_arm(frontend):
    parts = sorted(glob.glob(os.path.join(RUN, f"features-{frontend}-train-*.npz")))
    loaded = [dict(np.load(p, allow_pickle=False)) for p in parts]
    return {k: np.concatenate([d[k] for d in loaded]) for k in loaded[0]}, parts


def fit_predict(make, X, y, folds):
    pred = np.empty_like(y)
    for f in np.unique(folds):
        te = folds == f
        m = make()
        m.fit(X[~te], y[~te])
        pred[te] = m.predict(X[te])
    return pred


def svm():
    return _Pipe(StandardScaler(), SVC(kernel="rbf", C=1.0, gamma="scale"))


def rf():
    return RandomForestClassifier(n_estimators=500, random_state=0, n_jobs=-1)


class _Pipe:
    def __init__(self, scaler, clf):
        self.s, self.c = scaler, clf

    def fit(self, X, y):
        self.c.fit(self.s.fit_transform(X), y)

    def predict(self, X):
        return self.c.predict(self.s.transform(X))


def mcnemar(old_ok, new_ok):
    b = int((new_ok & ~old_ok).sum())
    c = int((old_ok & ~new_ok).sum())
    n, k = b + c, min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return b, c, min(1.0, 2 * tail)


def boot(new_ok, old_ok, clusters):
    ids, inv = np.unique(clusters, return_inverse=True)
    d_by = np.bincount(inv, weights=new_ok.astype(float) - old_ok.astype(float), minlength=len(ids))
    n_by = np.bincount(inv, minlength=len(ids)).astype(float)
    rng = np.random.default_rng(BOOT_SEED)
    stats = np.empty(BOOT_N)
    for i in range(BOOT_N):
        pick = rng.integers(0, len(ids), len(ids))
        stats[i] = d_by[pick].sum() / n_by[pick].sum()
    point = float(new_ok.mean() - old_ok.mean())
    return point, float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def verdict(d, lo, hi, discordant):
    if discordant < 40:
        return "inconclusive"
    if d >= 0.03 and lo > 0:
        return "supported"
    if hi < 0:
        return "refuted"
    if lo >= -0.05 and hi <= 0.05:
        return "tie"
    return "inconclusive"


def structural_checks(arms, results, progress, receipts_ok, cohort_files):
    """Checks that need no refit. Returns a list of (name, ok, detail)."""
    out = []
    a, b = arms["log"], arms["pcen"]
    same = all(len(a[k]) == len(b[k]) and np.array_equal(a[k], b[k]) for k in KEYS)
    out.append(("arms share slice identity and order", same, "name, fsID, salience, fold, classID equal across log and pcen"))
    out.append(("feature shape", a["X"].shape[1] == 275 and b["X"].shape[1] == 275 and a["X"].shape[0] == b["X"].shape[0],
                f"log {a['X'].shape}, pcen {b['X'].shape}; PROTOCOL.md says 275 dims"))
    out.append(("features finite", bool(np.isfinite(a["X"]).all() and np.isfinite(b["X"]).all()), "no NaN or inf"))
    out.append(("slice names unique", len(np.unique(a["name"])) == len(a["name"]), f"{len(a['name'])} slices"))
    parsed = np.array([[int(t) for t in str(n).rsplit(".", 1)[0].split("-")[:2]] for n in a["name"]])
    for arm, d in arms.items():
        out.append((f"{arm}: filename fsID and classID match columns",
                    bool(np.array_equal(parsed[:, 0], d["fsID"]) and np.array_equal(parsed[:, 1], d["classID"])),
                    "UrbanSound8K names are fsID-classID-occurrence-slice.wav"))
    out.append(("salience in {1,2}, fold in 1..10, classID in 0..9",
                bool(set(np.unique(a["salience"])) <= {1, 2} and set(np.unique(a["fold"])) <= set(range(1, 11))
                     and set(np.unique(a["classID"])) <= set(range(10))), ""))
    # released folds are fixed by PROTOCOL.md; recordings split across folds go to "observations"
    fold_per_group, leak = {}, 0
    for fs, c, fo in zip(a["fsID"], a["classID"], a["fold"]):
        if fold_per_group.setdefault((int(fs), int(c)), int(fo)) != int(fo):
            leak += 1
    out.append(("fold constant within each recording and class", leak == 0, f"{leak} slices in a second fold"))
    out.append(("all 10 folds present", len(np.unique(a["fold"])) == 10, ""))
    sal = a["salience"]
    counts = {"n_slices": len(sal), "n_bg": int((sal == 2).sum()), "n_fg": int((sal == 1).sum()),
              "n_bg_recordings": len(np.unique(a["fsID"][sal == 2]))}
    for k, v in counts.items():
        out.append((f"count {k}", results.get(k) == v, f"recomputed {v}, reported {results.get(k)}"))
    # cohort rule: shards in index order, skipping the development shard, until background reaches 1281
    shard_idx = [int(os.path.basename(p).split("-")[3].split(".")[0]) for p in cohort_files]
    want = [i for i in range(16) if i != DEV_SHARD][:len(shard_idx)]
    per_shard = [int((np.load(p)["salience"] == 2).sum()) for p in cohort_files]
    prog_bg = [r["bg"] for r in progress if "shard" in r]
    cum = np.cumsum(per_shard)
    rule = (shard_idx == want and per_shard == prog_bg and cum[-1] >= N_BG_REQUIRED
            and (len(cum) == 1 or cum[-2] < N_BG_REQUIRED))
    out.append(("cohort stop rule", bool(rule), f"shards {shard_idx}, background per shard {per_shard}, cumulative {cum.tolist()}"))
    out.append(("development shard excluded", DEV_SHARD not in shard_idx, ""))
    out.append(("results.json shard list matches feature files",
                [s[:11] for s in results.get("shards", [])] == [os.path.basename(p)[len("features-log-"):-4] for p in cohort_files], ""))
    out.append(("receipts: exit 0 and parquet sha256 equal environment/shards.json", receipts_ok[0], receipts_ok[1]))
    return out


def metric_checks(arms, results, ok):
    out, rec = [], {}
    sal, fs, folds = arms["log"]["salience"], arms["log"]["fsID"], arms["log"]["fold"]
    bg, fg = sal == 2, sal == 1
    for model in ("svm_rbf", "random_forest"):
        for fe in ("log", "pcen"):
            o = ok[(model, fe)]
            got = {"mean_fold_accuracy": float(np.mean([o[folds == f].mean() for f in np.unique(folds)])),
                   "fg_accuracy": float(o[fg].mean()), "bg_accuracy": float(o[bg].mean())}
            rep = results["models"].get(f"{model}/{fe}", {})
            for k, v in got.items():
                out.append((f"{model}/{fe} {k}", abs(rep.get(k, float("nan")) - v) <= EXACT_TOL, f"recomputed {v:.6f}, reported {rep.get(k)}"))
            rec[f"{model}/{fe}"] = got
    new, old = ok[("svm_rbf", "pcen")], ok[("svm_rbf", "log")]
    d, lo, hi = boot(new[bg], old[bg], fs[bg])
    b, c, p = mcnemar(old[bg], new[bg])
    pr = results["primary"]
    out.append(("primary diff", abs(pr["diff"] - d) <= EXACT_TOL, f"recomputed {d:.6f}, reported {pr['diff']}"))
    out.append(("primary ci95 within 1 point", abs(pr["ci95"][0] - lo) <= CI_TOL and abs(pr["ci95"][1] - hi) <= CI_TOL,
                f"recomputed [{lo:.4f}, {hi:.4f}], reported {pr['ci95']}"))
    out.append(("mcnemar counts", pr["mcnemar"]["pcen_only"] == b and pr["mcnemar"]["log_only"] == c and pr["discordant"] == b + c,
                f"recomputed pcen_only {b}, log_only {c}"))
    out.append(("mcnemar p", abs(pr["mcnemar"]["p"] - p) <= 1e-9 * max(p, 1e-300) + 1e-15, f"recomputed {p:.4g}, reported {pr['mcnemar']['p']}"))
    v_mine, v_rep = verdict(d, lo, hi, b + c), verdict(pr["diff"], *pr["ci95"], pr["discordant"])
    out.append(("verdict", pr["verdict"] == v_mine == v_rep, f"from recomputed interval {v_mine}, from reported interval {v_rep}, reported {pr['verdict']}"))
    out.append(("underpowered flag", pr["underpowered"] == (int(bg.sum()) < N_BG_REQUIRED), ""))
    dfg, lofg, hifg = boot(new[fg], old[fg], fs[fg])
    mc = results["mechanism_check"]
    out.append(("mechanism fg diff", abs(mc["fg_diff"] - dfg) <= EXACT_TOL, f"recomputed {dfg:.6f}"))
    out.append(("mechanism fg ci95 within 1 point", abs(mc["fg_ci95"][0] - lofg) <= CI_TOL and abs(mc["fg_ci95"][1] - hifg) <= CI_TOL,
                f"recomputed [{lofg:.4f}, {hifg:.4f}]"))
    out.append(("mechanism passes flag", mc["passes"] == bool(d - dfg > 0) and abs(mc["bg_minus_fg_gain"] - (d - dfg)) <= EXACT_TOL, ""))
    rd, rlo, rhi = boot(ok[("random_forest", "pcen")][bg], ok[("random_forest", "log")][bg], fs[bg])
    rs = results["secondary_rf_bg"]
    out.append(("rf bg diff", abs(rs["diff"] - rd) <= EXACT_TOL, f"recomputed {rd:.6f}"))
    out.append(("rf bg ci95 within 1 point", abs(rs["ci95"][0] - rlo) <= CI_TOL and abs(rs["ci95"][1] - rhi) <= CI_TOL,
                f"recomputed [{rlo:.4f}, {rhi:.4f}]"))
    rec["primary"] = {"diff": d, "ci95": [lo, hi], "pcen_only": b, "log_only": c, "p": p, "verdict": v_mine}
    rec["fg_diff"], rec["rf_bg_diff"] = dfg, rd
    return out, rec


def receipt_check(shards_json):
    want = {e["file"]: e["sha256"] for e in shards_json}
    bad = []
    for r in sorted(glob.glob(os.path.join(RUN, "*.receipt.json.gz"))):
        with gzip.open(r) as f:
            rec = json.load(f)
        if rec["returncode"] != 0:
            bad.append(f"{os.path.basename(r)} exit {rec['returncode']}")
        for path, h in rec["input_sha256"].items():
            if want.get(os.path.basename(path)) != h:
                bad.append(f"{os.path.basename(r)} sha256 mismatch")
    n = len(glob.glob(os.path.join(RUN, "*.receipt.json.gz")))
    return (not bad and n > 0, f"{n} receipts; problems: {bad or 'none'}")


def main():
    results_path = os.path.join(RUN, "results.json")
    results = json.load(open(results_path))
    progress = [json.loads(line) for line in open(os.path.join(RUN, "progress.jsonl"))]
    shards_json = json.load(open(os.path.join(PKG, "environment", "shards.json")))
    arms, files = {}, {}
    for fe in ("log", "pcen"):
        arms[fe], files[fe] = load_arm(fe)
    receipts = receipt_check(shards_json)
    checks = structural_checks(arms, results, progress, receipts, files["log"])

    y, folds = arms["log"]["classID"], arms["log"]["fold"]
    ok = {}
    for model, make in (("svm_rbf", svm), ("random_forest", rf)):
        for fe in ("log", "pcen"):
            ok[(model, fe)] = fit_predict(make, arms[fe]["X"], y, folds) == y
    mchecks, recomputed = metric_checks(arms, results, ok)
    checks += mchecks
    passed = all(c[1] for c in checks)

    # planted corruptions; each must make at least one check fail
    def rejects(arms_c, results_c, progress_c=progress, ok_c=ok):
        s = structural_checks(arms_c, results_c, progress_c, receipts, files["log"])
        try:
            m, _ = metric_checks(arms_c, results_c, ok_c)
        except Exception as exc:  # a corruption that breaks the arithmetic is also a rejection
            m = [("metric arithmetic", False, repr(exc))]
        return not all(c[1] for c in s + m)

    corruptions = []
    rng = np.random.default_rng(1)
    a = copy.deepcopy(arms)
    perm = rng.permutation(len(a["pcen"]["name"]))
    a["pcen"] = {k: v[perm] for k, v in a["pcen"].items()}
    corruptions.append({"name": "reorder the pcen arm's slices", "rejected": rejects(a, results)})
    r = copy.deepcopy(results)
    r["models"]["svm_rbf/pcen"]["bg_accuracy"] += 1 / 1370
    corruptions.append({"name": "raise one reported score by one background slice", "rejected": rejects(arms, r)})
    a = copy.deepcopy(arms)
    keep = np.ones(len(a["log"]["name"]), bool)
    keep[np.flatnonzero(a["log"]["salience"] == 2)[0]] = False
    a = {fe: {k: v[keep] for k, v in d.items()} for fe, d in a.items()}
    ok_c = {k: v[keep] for k, v in ok.items()}
    corruptions.append({"name": "drop one background slice from both arms", "rejected": rejects(a, results, ok_c=ok_c)})
    a = copy.deepcopy(arms)
    for fe in a:
        a[fe]["classID"][0] = (a[fe]["classID"][0] + 1) % 10
    corruptions.append({"name": "flip one label in both arms", "rejected": rejects(a, results)})
    a = copy.deepcopy(arms)
    a["pcen"]["salience"][np.flatnonzero(a["pcen"]["salience"] == 1)[0]] = 2
    corruptions.append({"name": "flip one salience label in the pcen arm", "rejected": rejects(a, results)})

    rec_folds = {}
    for fs, fo in zip(arms["log"]["fsID"], arms["log"]["fold"]):
        rec_folds.setdefault(int(fs), set()).add(int(fo))
    multi = {k: sorted(v) for k, v in rec_folds.items() if len(v) > 1}
    n_multi = int(np.isin(arms["log"]["fsID"], list(multi)).sum())
    observations = [f"{len(multi)} of {len(rec_folds)} recordings span two folds ({n_multi} of {len(y)} slices), "
                    f"each split by class: {multi}. The paper says all slices of one Freesound recording share a fold; "
                    "the released folds do not for these. The protocol uses the released folds, so this is not gated."]
    inputs = {os.path.relpath(p, PKG): sha256(p) for p in
              [results_path, os.path.join(RUN, "progress.jsonl"), os.path.join(PKG, "environment", "shards.json")] + files["log"] + files["pcen"]}
    record = {"validator": "validate/validate_extension.py", "run_dir": os.path.relpath(RUN, PKG), "inputs": inputs,
              "passed": bool(passed and all(c["rejected"] for c in corruptions)),
              "checks": [{"name": n, "ok": bool(o), "detail": d} for n, o, d in checks],
              "corruption_tests": corruptions,
              "observations": observations,
              "recomputed": {"primary_endpoint": recomputed["primary"]["diff"], **recomputed},
              "tolerances": {"accuracies_and_diffs": EXACT_TOL, "bootstrap_bounds": CI_TOL}}
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed {record['passed']}; {sum(c[1] for c in checks)} of {len(checks)} checks ok; "
          f"{sum(c['rejected'] for c in corruptions)} of {len(corruptions)} corruptions rejected")
    for n, o, d in checks:
        if not o:
            print("FAILED", n, d)


if __name__ == "__main__":
    main()
