"""Exact, faster E-score for the oracle search and codebook scoring.

metrics.contrast_metrics(rgb, gray) recomputes the CIELAB conversion of the whole image
and re-draws the random pixel pairs on EVERY call. The oracle search calls it ~200 times
per image (150 Dirichlet samples + 1 + 50 hill-climb steps) and the scoring of a codebook K
times per image, always with the same rgb -- so almost all of that work is repeated.

ContrastScorer does the rgb-only work once per image (Lab conversion, pair sampling,
colour distances, colour-threshold masks) and then scores any grayscale in a fraction of
the time. It draws the pairs with the same generator, seed and call order as
metrics.contrast_metrics, and evaluates the same expressions in the same order, so the
result is IDENTICAL (bit-for-bit), not approximately equal.
test_m2.py checks this.

    sc = ContrastScorer(rgb)                       # full metric: taus 1..40, 4000 pairs
    sq = ContrastScorer(rgb, taus=range(5, 41, 5), n_pairs=2500)   # the oracle's quick metric
    sc.E(gray) == metrics.contrast_metrics(rgb, gray)["E"]          # True
"""
import numpy as np

from color import srgb_to_lab
from metrics import _sample_pairs


class ContrastScorer:
    def __init__(self, rgb, taus=range(1, 41), n_pairs=4000, seed=0):
        rgb = np.asarray(rgb, np.float64)
        if rgb.max() > 1.0:
            rgb = rgb / 255.0
        lab = srgb_to_lab(rgb).reshape(-1, 3)
        self.n_pixels = lab.shape[0]
        rng = np.random.default_rng(seed)
        self.i, self.j = _sample_pairs(lab.shape[0], n_pairs, rng)
        self.d_color = np.linalg.norm(lab[self.i] - lab[self.j], axis=1)
        self.taus = list(taus)
        self.omegas = [self.d_color >= t for t in self.taus]
        self.has_omega = [bool(o.any()) for o in self.omegas]

    def scores(self, gray):
        g = np.clip(np.asarray(gray, np.float64), 0, 1).reshape(-1) * 100.0
        if g.shape[0] != self.n_pixels:
            raise ValueError(f"gray has {g.shape[0]} pixels, scorer was built for {self.n_pixels}")
        d_gray = np.abs(g[self.i] - g[self.j])
        d_color = self.d_color
        ccpr, ccfr, escore = [], [], []
        for t, omega, has in zip(self.taus, self.omegas, self.has_omega):
            theta = d_gray >= t
            p = float((d_gray[omega] >= t).mean()) if has else 0.0
            f = 1.0 - float((d_color[theta] < t).mean()) if theta.any() else 1.0
            e = 0.0 if (p + f) == 0 else 2 * p * f / (p + f)
            ccpr.append(p); ccfr.append(f); escore.append(e)
        return {"CCPR": float(np.mean(ccpr)), "CCFR": float(np.mean(ccfr)),
                "E": float(np.mean(escore))}

    def E(self, gray):
        return self.scores(gray)["E"]
