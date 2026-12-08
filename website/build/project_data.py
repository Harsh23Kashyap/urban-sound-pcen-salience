"""Write public/data.json from validated results only. Fails if a validation did not pass, its input hash changed,
or a projected case value is not one of its claim's display values."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")

# Each case is one measured condition from results/extension/results.json, tied to the claims that state it.
CASES = [
    {"id": "svm-bg", "title": "SVM, background slices", "setting": "RBF SVM, slices the annotators marked background",
     "claims": ["C1", "C2"], "acc": ("models", "svm_rbf/log", "bg_accuracy"), "acc_pcen": ("models", "svm_rbf/pcen", "bg_accuracy"),
     "n": ("n_bg",), "diff": ("primary", "diff"), "ci": ("primary", "ci95")},
    {"id": "svm-fg", "title": "SVM, foreground slices", "setting": "RBF SVM, slices the annotators marked foreground",
     "claims": ["C5", "C6"], "acc": ("models", "svm_rbf/log", "fg_accuracy"), "acc_pcen": ("models", "svm_rbf/pcen", "fg_accuracy"),
     "n": ("n_fg",), "diff": ("mechanism_check", "fg_diff"), "ci": ("mechanism_check", "fg_ci95")},
    {"id": "rf-bg", "title": "Random forest, background slices", "setting": "500-tree random forest, background slices",
     "claims": ["C7"], "acc": ("models", "random_forest/log", "bg_accuracy"), "acc_pcen": ("models", "random_forest/pcen", "bg_accuracy"),
     "n": ("n_bg",), "diff": ("secondary_rf_bg", "diff"), "ci": ("secondary_rf_bg", "ci95")},
    {"id": "svm-folds", "title": "SVM, mean over folds", "setting": "RBF SVM, mean of the 10 fold accuracies, all slices",
     "claims": ["C8"], "acc": ("models", "svm_rbf/log", "mean_fold_accuracy"), "acc_pcen": ("models", "svm_rbf/pcen", "mean_fold_accuracy"),
     "n": None, "diff": None, "ci": None},
    {"id": "rf-folds", "title": "Random forest, mean over folds", "setting": "Random forest, mean of the 10 fold accuracies, all slices",
     "claims": ["C8"], "acc": ("models", "random_forest/log", "mean_fold_accuracy"), "acc_pcen": ("models", "random_forest/pcen", "mean_fold_accuracy"),
     "n": None, "diff": None, "ci": None},
]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def get(obj, path):
    for k in path:
        obj = obj[k]
    return obj


def pct(x):
    return f"{x * 100:.1f}"


def project_cases(results, claims):
    out = []
    for spec in CASES:
        shown = set()
        for cid in spec["claims"]:
            shown.update(claims[cid]["display_values"])
        case = {"id": spec["id"], "title": spec["title"], "setting": spec["setting"], "claim_ids": spec["claims"],
                "log_pct": pct(get(results, spec["acc"])), "pcen_pct": pct(get(results, spec["acc_pcen"]))}
        if spec["n"]:
            case["n"] = str(get(results, spec["n"]))
        if spec["diff"]:
            case["diff_pts"] = pct(get(results, spec["diff"]))
            lo, hi = get(results, spec["ci"])
            case["ci_pts"] = [pct(lo), pct(hi)]
        for key in ("log_pct", "pcen_pct", "n"):
            if key in case:
                assert case[key] in shown, f"{spec['id']} {key}={case[key]} not in display values of {spec['claims']}"
        if "diff_pts" in case:
            assert case["diff_pts"] in shown or case["diff_pts"].lstrip("-") in shown, f"{spec['id']} diff {case['diff_pts']}"
            for v in case["ci_pts"]:
                assert v in shown, f"{spec['id']} interval end {v} not in display values"
        out.append(case)
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims_list = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    claims = {c["id"]: c for c in claims_list}
    results = json.load(open(os.path.join(PKG, "results", "extension", "results.json")))
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims_list],
            "cases": project_cases(results, claims),
            "verdict": results["primary"]["verdict"]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
