"""Cohort rule, power arithmetic and the paired primary analysis for the sealed PCEN vs log-mel comparison."""
import math

import numpy as np
from scipy.stats import norm

DEV_SHARD_INDEX = 11
N_SHARDS = 16
EQUIVALENCE_MARGIN = 0.05
SUPPORT_THRESHOLD = 0.03
DISCORDANT_FLOOR = 40
N_BOOT = 2000
BOOT_SEED = 20261205


def cohort_order():
    """Evaluation shards in index order, the development shard excluded."""
    return [i for i in range(N_SHARDS) if i != DEV_SHARD_INDEX]


def take_until(bg_counts, n_bg_required):
    """Number of shards from cohort_order() needed so the cumulative background count reaches the requirement."""
    total = 0
    for k, c in enumerate(bg_counts, start=1):
        total += c
        if total >= n_bg_required:
            return k
    return None


def mcnemar_n(discordant_fraction, effect, alpha=0.05, power=0.8):
    """Pairs needed for a two-sided McNemar test to detect a paired accuracy difference (Connor 1987 approximation)."""
    za, zb = norm.ppf(1 - alpha / 2), norm.ppf(power)
    pd = discordant_fraction
    return math.ceil((za * math.sqrt(pd) + zb * math.sqrt(pd - effect ** 2)) ** 2 / effect ** 2)


def paired_se(discordant_fraction, n):
    return math.sqrt(discordant_fraction / n)


def cluster_bootstrap_diff(ok_new, ok_old, clusters, n_boot=N_BOOT, seed=BOOT_SEED):
    """Accuracy difference new minus old with a 95% percentile interval resampling whole source recordings."""
    ok_new, ok_old = np.asarray(ok_new, bool), np.asarray(ok_old, bool)
    ids, inv = np.unique(clusters, return_inverse=True)
    d = ok_new.astype(float) - ok_old.astype(float)
    sums = np.bincount(inv, weights=d, minlength=len(ids))
    counts = np.bincount(inv, minlength=len(ids))
    rng = np.random.default_rng(seed)
    boots = np.empty(n_boot)
    for b in range(n_boot):
        pick = rng.integers(0, len(ids), len(ids))
        boots[b] = sums[pick].sum() / counts[pick].sum()
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return float(d.mean()), float(lo), float(hi)


def verdict(diff, lo, hi):
    if lo > 0 and diff >= SUPPORT_THRESHOLD:
        return "supported"
    if hi < 0:
        return "refuted"
    if lo >= -EQUIVALENCE_MARGIN and hi <= EQUIVALENCE_MARGIN:
        return "tie"
    return "inconclusive"
