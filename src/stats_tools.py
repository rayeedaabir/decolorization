"""The statistics of every table, in one place:

  paired_compare(a, b)      per-image paired comparison of two methods/configs:
                            mean difference, 95 % bootstrap CI, Wilcoxon signed-rank p,
                            matched-pairs rank-biserial effect size r, win count
  seed_compare(a, b)        seed-level paired t-test (one value per seed and arm)
  holm(pvals)               Holm-Bonferroni adjusted p-values (family-wise error control)
  compare_family(...)       several arms vs one reference, Holm-adjusted within the family
  friedman_nemenyi(M)       ranking test across k methods on n images + Nemenyi critical
                            difference (for the CD diagram)

Conventions
  * a, b are per-image arrays aligned image-by-image (same images, same order). NaNs
    (e.g. CCPR-iso undefined on near-monochrome images) are dropped pairwise, and the
    number of images actually used is always returned.
  * "higher is better" unless you pass higher_is_better=False (NIQE, BRISQUE, latency).
  * scipy is used when installed (exact Wilcoxon for small n, studentized range for
    Nemenyi); without it the numpy fallbacks from metrics.py are used.
"""
import math

import numpy as np

try:
    from scipy import stats as _st
except Exception:          # pragma: no cover
    _st = None


# ----------------------------------------------------------------------------- helpers
def _paired(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape:
        raise ValueError(f"paired arrays differ in shape: {a.shape} vs {b.shape}")
    m = np.isfinite(a) & np.isfinite(b)
    return a[m], b[m], int(m.sum()), int((~m).sum())


def _rank(x):
    if _st is not None:
        return _st.rankdata(x)
    from metrics import _rankdata
    return _rankdata(x)


def bootstrap_ci(d, n_boot=10000, alpha=0.05, seed=0):
    """Percentile bootstrap CI of the mean of d."""
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    if len(d) == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = d[rng.integers(0, len(d), size=(n_boot, len(d)))].mean(1)
    return float(np.quantile(means, alpha / 2)), float(np.quantile(means, 1 - alpha / 2))


def rank_biserial(d):
    """Matched-pairs rank-biserial correlation for paired differences d (zeros dropped).

    r = (W+ - W-) / (W+ + W-), in [-1, 1]. Rough reading: |r| ~0.1 small, ~0.3 medium,
    ~0.5 large. Positive = the first arm tends to be higher."""
    d = np.asarray(d, float)
    d = d[np.isfinite(d) & (d != 0)]
    if len(d) == 0:
        return float("nan")
    r = _rank(np.abs(d))
    wp, wm = float(r[d > 0].sum()), float(r[d < 0].sum())
    return (wp - wm) / (wp + wm)


def wilcoxon_p(d):
    """Two-sided Wilcoxon signed-rank p for paired differences d."""
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    if np.all(d == 0) or len(d) < 2:
        return float("nan")
    if _st is not None:
        try:
            return float(_st.wilcoxon(d, zero_method="wilcox").pvalue)
        except ValueError:
            return float("nan")
    from metrics import wilcoxon_signed_rank
    return wilcoxon_signed_rank(d)[0]


# ----------------------------------------------------------------------------- comparisons
def paired_compare(a, b, higher_is_better=True, n_boot=10000, seed=0):
    """Per-image paired comparison of arm a against arm b."""
    a, b, n, dropped = _paired(a, b)
    d = a - b
    lo, hi = bootstrap_ci(d, n_boot=n_boot, seed=seed)
    better = (d > 0) if higher_is_better else (d < 0)
    return {
        "n": n, "n_dropped_nan": dropped,
        "mean_a": float(a.mean()) if n else float("nan"),
        "mean_b": float(b.mean()) if n else float("nan"),
        "mean_diff": float(d.mean()) if n else float("nan"),
        "ci_lo": lo, "ci_hi": hi,
        "p": wilcoxon_p(d),
        "r": rank_biserial(d),
        "wins_a": int(better.sum()),
        "ties": int((d == 0).sum()),
    }


def seed_compare(a, b):
    """Seed-level paired t-test: a[i], b[i] are the same seed's result for two arms."""
    a, b, n, _ = _paired(a, b)
    d = a - b
    out = {"n_seeds": n, "mean_diff": float(d.mean()) if n else float("nan"),
           "sd_diff": float(d.std(ddof=1)) if n > 1 else float("nan")}
    if n < 2 or np.all(d == d[0]):
        out.update(t=float("nan"), p=float("nan"))
        return out
    t = d.mean() / (d.std(ddof=1) / math.sqrt(n))
    if _st is not None:
        p = float(2 * _st.t.sf(abs(t), n - 1))
    else:
        p = float("nan")
    out.update(t=float(t), p=p)
    return out


def holm(pvals):
    """Holm-Bonferroni step-down adjusted p-values (same order as input; NaN kept)."""
    p = np.asarray(pvals, float)
    out = np.full_like(p, np.nan)
    ok = np.where(np.isfinite(p))[0]
    m = len(ok)
    if m == 0:
        return out
    order = ok[np.argsort(p[ok])]
    running = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, (m - rank) * p[idx])
        running = max(running, adj)          # enforce monotonicity
        out[idx] = running
    return out


def compare_family(arms, reference, higher_is_better=True, n_boot=10000):
    """Compare every arm in `arms` (dict name -> per-image array) with arms[reference].

    One ablation table = one family; p-values are Holm-adjusted within it.
    Returns a list of dict rows (reference row first, without a test)."""
    ref = arms[reference]
    rows = [{"arm": reference, "mean": float(np.nanmean(ref)), "n": int(np.isfinite(ref).sum()),
             "is_reference": True}]
    tests = []
    for name, x in arms.items():
        if name == reference:
            continue
        c = paired_compare(x, ref, higher_is_better, n_boot=n_boot)
        c.update(arm=name, mean=c["mean_a"], is_reference=False)
        tests.append(c)
    adj = holm([t["p"] for t in tests])
    for t, pa in zip(tests, adj):
        t["p_holm"] = float(pa)
    return rows + tests


# ----------------------------------------------------------------------------- ranking test
def friedman_nemenyi(M, names=None, higher_is_better=True, alpha=0.05):
    """Friedman test across k methods on n images, plus Nemenyi critical difference.

    M: (n_images, k_methods); rows with any NaN are dropped.
    Returns dict with average ranks (rank 1 = best), Friedman chi2/p, and CD.
    Two methods differ significantly if their average ranks differ by more than CD.
    """
    M = np.asarray(M, float)
    M = M[np.all(np.isfinite(M), axis=1)]
    n, k = M.shape
    names = list(names) if names is not None else [f"m{i}" for i in range(k)]
    X = -M if higher_is_better else M          # rank 1 = best
    R = np.vstack([_rank(row) for row in X])
    avg = R.mean(0)
    if _st is not None and k >= 3:
        chi2, p = _st.friedmanchisquare(*[M[:, j] for j in range(k)])
        q = float(_st.studentized_range.ppf(1 - alpha, k, np.inf) / math.sqrt(2))
    else:
        chi2 = 12 * n / (k * (k + 1)) * (np.sum(avg ** 2) - k * (k + 1) ** 2 / 4)
        p, q = float("nan"), float("nan")
    cd = q * math.sqrt(k * (k + 1) / (6.0 * n)) if np.isfinite(q) else float("nan")
    order = np.argsort(avg)
    return {"n": n, "k": k, "friedman_chi2": float(chi2), "friedman_p": float(p),
            "q_alpha": q, "cd": float(cd),
            "avg_rank": {names[j]: float(avg[j]) for j in order}}


def fmt_p(p):
    if not np.isfinite(p):
        return "n/a"
    if p < 1e-300:                      # below about 1e-308 a float64 is stored as 0; a p value is never 0
        return "< 1e-300"
    return f"{p:.1e}" if p < 1e-3 else f"{p:.3f}"
