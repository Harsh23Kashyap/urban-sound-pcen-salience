"""Check an exported comparison file against the published data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Exit 0 when the data hash, claim ids and every case value match; exit 1 otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    exp = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "dist", "data.json")
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    cases = {c["id"]: c for c in data["cases"]}
    claim_ids = {c["id"] for c in data["claims"]}
    need = set()
    for key in ("selected", "compared_with"):
        c = exp.get(key)
        if not isinstance(c, dict) or c.get("id") not in cases:
            problems.append(f"{key} is not a known case")
            continue
        if c != cases[c["id"]]:
            problems.append(f"{key} values differ from data.json case {c['id']}")
        need.update(cases[c["id"]]["claim_ids"])
    ids = exp.get("claim_ids", [])
    if not set(ids) <= claim_ids:
        problems.append("unknown claim ids in export")
    if set(ids) != need:
        problems.append("claim_ids do not match the exported cases")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
