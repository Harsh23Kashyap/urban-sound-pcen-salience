"""Discriminating-power check on the development slice (one calculation, before the seal)."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import analysis  # noqa: E402
from prt import integrity  # noqa: E402

p = np.load(os.path.join(PKG, "results", "baseline-dev", "predictions.npz"))
f = np.load(os.path.join(PKG, "results", "baseline-dev", "features-log.npz"))
bg = p["salience"] == 2
svm_ok, rf_ok = (p["svm_rbf"] == p["y"])[bg], (p["random_forest"] == p["y"])[bg]
clusters = f["fsID"][bg]
pd_obs = float(np.mean(svm_ok != rf_ok))
diff, lo, hi = analysis.cluster_bootstrap_diff(svm_ok, rf_ok, clusters)
se_iid = analysis.paired_se(pd_obs, int(bg.sum()))
se_cluster = (hi - lo) / (2 * 1.96)
design_effect = (se_cluster / se_iid) ** 2
pd_plan = 0.25
grid = {}
for effect in (0.04, 0.05, 0.06):
    n_iid = analysis.mcnemar_n(pd_plan, effect)
    grid[str(effect)] = {"n_bg_iid": n_iid, "n_bg_required": int(np.ceil(n_iid * max(1.0, design_effect)))}
effect = 0.06
n_req = grid[str(effect)]["n_bg_required"]
out = {
    "dev_bg_slices": int(bg.sum()), "dev_bg_recordings": int(len(np.unique(clusters))),
    "proxy": "SVM vs random forest on dev BG slices, log-mel features (no PCEN run before the seal)",
    "proxy_discordant_fraction": pd_obs, "proxy_diff_svm_minus_rf": diff, "proxy_ci95": [lo, hi],
    "se_iid": se_iid, "se_cluster_bootstrap": se_cluster, "design_effect": design_effect,
    "planning_discordant_fraction": pd_plan, "effect_grid": grid, "chosen_effect": effect, "n_bg_required": n_req,
    "expected_se_at_required": analysis.paired_se(pd_plan, n_req) * np.sqrt(max(1.0, design_effect)),
}
with integrity.open_new(os.path.join(PKG, "results", "power-check.json")) as fh:
    json.dump(out, fh, indent=1)
print(json.dumps(out, indent=1))
