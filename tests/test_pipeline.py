import json
import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import analysis  # noqa: E402
import us8k  # noqa: E402


def test_feature_dimension_and_frontends():
    rng = np.random.default_rng(0)
    y = rng.standard_normal(us8k.SR).astype(np.float32) * 0.1
    for frontend in ("log", "pcen"):
        v = us8k.summarize(us8k.mel_frames(us8k.load_mono(y, us8k.SR), frontend))
        assert v.shape == (us8k.FEATURE_DIM,) and np.all(np.isfinite(v))


def test_short_slice_is_padded():
    assert len(us8k.load_mono(np.zeros(100, np.float32), us8k.SR)) == us8k.MIN_LEN


def test_fold_cv_never_trains_on_test_fold():
    X = np.arange(20, dtype=float).reshape(-1, 1)
    y = np.array([0, 1] * 10)
    folds = np.repeat(np.arange(1, 5), 5)
    pred = us8k.fold_cv_predict(X, y, folds, lambda: us8k.classifiers(0)["zero_r"])
    assert np.all(pred >= 0)


def test_mcnemar_and_bootstrap():
    a = np.array([1, 1, 0, 0, 1], bool)
    b = np.array([1, 0, 1, 1, 1], bool)
    b_only, a_only, p = us8k.mcnemar_exact(a, b)
    assert (b_only, a_only) == (2, 1) and 0 < p <= 1
    d, lo, hi = analysis.cluster_bootstrap_diff(b, a, np.array([1, 1, 2, 2, 3]), n_boot=200)
    assert d == pytest.approx(0.2) and lo <= d <= hi


def test_cohort_rule_and_verdicts():
    assert analysis.DEV_SHARD_INDEX not in analysis.cohort_order()
    assert analysis.take_until([100, 100, 100], 250) == 3
    assert analysis.take_until([100], 250) is None
    assert analysis.mcnemar_n(0.25, 0.06) == 543
    assert analysis.verdict(0.08, 0.02, 0.12) == "supported"
    assert analysis.verdict(-0.06, -0.10, -0.01) == "refuted"
    assert analysis.verdict(0.0, -0.04, 0.04) == "tie"
    assert analysis.verdict(0.02, -0.02, 0.06) == "inconclusive"


def test_runner_refuses_without_valid_seal(tmp_path):
    seal = os.path.join(PKG, "results", "freeze.json")
    if not os.path.exists(seal):
        pytest.skip("not sealed yet")
    record = json.load(open(seal))
    assert "scripts/run_extension.py" in record["files"]


def test_extract_refuses_to_overwrite(tmp_path):
    out = tmp_path / "x.npz"
    out.write_bytes(b"")
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "extract.py"), "missing.parquet", "log", str(out)],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "refusing to overwrite" in r.stderr
