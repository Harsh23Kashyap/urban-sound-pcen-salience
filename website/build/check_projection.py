"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import project_cases  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims_list = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    claims = {c["id"]: c for c in claims_list}
    results = json.load(open(os.path.join(PKG, "results", "extension", "results.json")))
    problems = []
    if [c["id"] for c in data["claims"]] != [c["id"] for c in claims_list]:
        problems.append("claim ids or order differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if data["cases"] != project_cases(results, claims):
        problems.append("cases differ from a fresh projection of results/extension/results.json")
    if data["verdict"] != results["primary"]["verdict"]:
        problems.append("verdict differs from results.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
