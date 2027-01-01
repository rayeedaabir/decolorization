"""lu_rt.py -- Lu, Xu & Jia's real-time contrast-preserving decolorization, reimplemented.


  C. Lu, L. Xu, J. Jia, "Real-time contrast preserving decolorization", SIGGRAPH Asia 2012
  Technical Briefs, pp. 1-4, DOI 10.1145/2407746.2407780 (the 1-page poster of the same
  title is DOI 10.1145/2407156.2407174).

Both variants: grey g = wR R + wG G + wB B with the weights on the 0.1 grid of the simplex
(66 candidates); each candidate's mean log-likelihood over pixel pairs

    mean_pairs  log( exp(-((dg + d)/sigma)^2) + exp(-((dg - d)/sigma)^2) )

(dg = grey difference of the pair, d = its colour difference; the brief's Eq. 1 in the form
the code uses) is computed and the highest wins. The weights are then applied to the
full-resolution image and rounded to 8 bits, as MATLAB's imlincomb does.

Two variants:
  code   ('lu_rt')        the implementation that circulates as the authors' MATLAB code,
         rtcprgb2gray.m (a third-party C++ port, github.com/atilimcetin/rtcprgb2gray, MIT
         licence, reproduces it; that port is the line-by-line reference here):
           - the image is sampled on a grid of about 64 x 64 pixels, aspect kept, nearest
             neighbour (64 / sqrt(H W) per side);
           - every grid pixel is paired with a random other grid pixel (one permutation);
           - plus horizontal and vertical neighbours on a grid of half that size;
           - d = RGB distance / 1.41 (RGB in [0, 1]); pairs with d < 0.05 are dropped;
           - sigma = 0.05.
  brief  ('lu_rt_brief')  the Technical Brief's text:
           - the image is sampled on a 64 x 64 grid (nearest neighbour);
           - 64^2 random pixel pairs on that grid;
           - d = CIELab distance / 100 (CIE76; / 100 puts it on the grey scale [0, 1]);
           - no threshold; sigma is not given in the brief, so the code's 0.05 is used.
Numerics: float64 and the identity log(e^-a^2 + e^-b^2) = -(|dg| - d)^2/s^2 +
log1p(exp(-4 |dg| d / s^2)), so no candidate underflows (the C++ port's float32 can).
The random pairs come from a fixed seed (0), so the method is deterministic; the sampling
pattern for an image size is built once and reused, as a camera pipeline would.
If no pair survives (a flat image), the first candidate of the code's loop order is used.

Also used by ablate.py (D23) to choose among any candidate weightings of any cue bank:
select_from_cues(img, cue_stack, protos, variant).

select_from_cues(..., clip=True) scores each candidate on the grey that will be
shown -- clipped to [0, 1] -- instead of on the unclipped weighted sum. With Lu's convex weights the
two are identical (a convex mix of [0, 1] cues never leaves [0, 1]); with affine weights they are
not. cap=x additionally excludes candidates whose share of sampled pixels outside [0, 1] exceeds x.
"""
import numpy as np

SIGMA = 0.05
THRESH = 0.05
SEED = 0
# the C++ port's wei() order: R outer, G inner, B = 1 - R - G
GRID = np.array([(i, j, 10 - i - j) for i in range(11) for j in range(11 - i)], np.float64) / 10.0
VARIANTS = ("code", "brief")
_PAIRS = {}


def _centres(n_out, n_in):
    """Nearest-neighbour sample positions: int((i + 0.5) * n_in / n_out), as in the C++ port."""
    return np.minimum(((np.arange(n_out) + 0.5) * n_in / n_out).astype(np.int64), n_in - 1)


def _pairs_code(H, W):
    s = 64.0 / np.sqrt(H * W)
    cols, rows = max(1, int(s * W + 0.5)), max(1, int(s * H + 0.5))
    xs, ys = _centres(cols, W), _centres(rows, H)
    x0, y0 = np.repeat(xs, rows), np.tile(ys, cols)            # C++ loop: i over cols, j over rows
    perm = np.random.default_rng(SEED).permutation(len(x0))
    parts = [(y0, x0, y0[perm], x0[perm])]
    c2, r2 = cols // 2, rows // 2
    if c2 >= 1 and r2 >= 1:
        xs2, ys2 = _centres(c2, W), _centres(r2, H)
        if c2 >= 2:                                            # horizontal neighbours
            xa, yy = np.repeat(xs2[:-1], r2), np.tile(ys2, c2 - 1)
            xb = np.repeat(xs2[1:], r2)
            parts.append((yy, xa, yy, xb))
        if r2 >= 2:                                            # vertical neighbours
            xx, ya = np.repeat(xs2, r2 - 1), np.tile(ys2[:-1], c2)
            yb = np.tile(ys2[1:], c2)
            parts.append((ya, xx, yb, xx))
    return tuple(np.concatenate([p[k] for p in parts]) for k in range(4))


def _pairs_brief(H, W):
    xs, ys = _centres(64, W), _centres(64, H)
    gx, gy = np.repeat(xs, 64), np.tile(ys, 64)
    ij = np.random.default_rng(SEED).integers(0, 64 * 64, size=(64 * 64, 2))
    return gy[ij[:, 0]], gx[ij[:, 0]], gy[ij[:, 1]], gx[ij[:, 1]]


def pairs(H, W, variant):
    key = (int(H), int(W), variant)
    if key not in _PAIRS:
        _PAIRS[key] = (_pairs_code if variant == "code" else _pairs_brief)(int(H), int(W))
    return _PAIRS[key]


def _lab(rgb01):
    """CIELab (L* 0-100) of an (n, 3) array of sRGB values in [0, 1] (OpenCV, D65)."""
    import cv2
    x = np.ascontiguousarray(rgb01.reshape(-1, 1, 3).astype(np.float32))
    return cv2.cvtColor(x, cv2.COLOR_RGB2Lab).reshape(-1, 3).astype(np.float64)


def _delta(img8, y0, x0, y1, x1, variant):
    """Colour difference of each pair and the mask of pairs kept."""
    c0 = img8[y0, x0].astype(np.float64) / 255.0
    c1 = img8[y1, x1].astype(np.float64) / 255.0
    if variant == "code":
        d = np.sqrt(((c0 - c1) ** 2).sum(1)) / 1.41
        return d, d >= THRESH
    d = np.sqrt(((_lab(c0) - _lab(c1)) ** 2).sum(1)) / 100.0
    return d, np.ones(len(d), bool)


def energies(diff, d, cands):
    """Mean log-likelihood of each candidate. diff: (n, C) cue differences of the pairs;
    d: (n,) colour differences; cands: (K, C) weightings."""
    if len(d) == 0:
        return np.full(len(cands), np.nan)
    A = diff @ (np.asarray(cands, np.float64).T / SIGMA)       # (n, K): dg / sigma
    np.abs(A, out=A)
    b = (d / SIGMA)[:, None]
    Q = A - b                                                  # (|dg| - d) / sigma
    Q *= Q
    A *= b
    A *= -4.0
    np.exp(A, out=A)
    np.log1p(A, out=A)                                         # log1p(exp(-4 |dg| d / sigma^2))
    A -= Q
    return A.mean(0)


def energies_grey(dg, d):
    """energies() from grey differences already formed: dg (n, K), d (n,). Same formula."""
    if len(d) == 0:
        return np.full(dg.shape[1], np.nan)
    A = np.abs(np.asarray(dg, np.float64)) / SIGMA
    b = (d / SIGMA)[:, None]
    Q = (A - b) ** 2
    return (np.log1p(np.exp(-4.0 * A * b)) - Q).mean(0)


def _argmax(e):
    return 0 if not np.any(np.isfinite(e)) else int(np.nanargmax(e))


def to_uint8(rgb):
    rgb = np.asarray(rgb)
    if rgb.dtype == np.uint8:
        return rgb
    return np.clip(np.floor(np.asarray(rgb, np.float64) * 255.0 + 0.5), 0, 255).astype(np.uint8)


def select(img8, variant="code"):
    """Index into GRID chosen for this uint8 RGB image."""
    y0, x0, y1, x1 = pairs(img8.shape[0], img8.shape[1], variant)
    d, keep = _delta(img8, y0, x0, y1, x1, variant)
    diff = (img8[y0, x0].astype(np.float64) - img8[y1, x1].astype(np.float64)) / 255.0
    return _argmax(energies(diff[keep], d[keep], GRID))


def select_from_cues(img8, stack, cands, variant="code", clip=False, cap=None):
    """D23: index of the candidate weighting (over the cue maps `stack`, (C,H,W) in [0,1])
    that Lu's criterion prefers; the colour differences come from the RGB image img8.
    clip=True: score the grey clipped to [0, 1] (what is shown). cap: exclude candidates whose
    share of sampled pixels outside [0, 1] exceeds cap (if every candidate does, the one that
    leaves the fewest is used)."""
    return _argmax(energy_scores(img8, stack, cands, variant, clip, cap))


def energy_scores(img8, stack, cands, variant="code", clip=False, cap=None):
    """The score select_from_cues() maximises, one per candidate (higher = better). Used by the
    frozen pipeline (pipeline.EnergySelector) so that video smoothing can work on the scores.
    With a cap, excluded candidates score -inf; if every candidate is excluded the scores are
    minus the share of pixels clipped (so the least-clipping candidate wins)."""
    y0, x0, y1, x1 = pairs(img8.shape[0], img8.shape[1], variant)
    d, keep = _delta(img8, y0, x0, y1, x1, variant)
    if not clip and cap is None:
        diff = (stack[:, y0, x0] - stack[:, y1, x1]).T
        return energies(diff[keep], d[keep], cands)
    Wt = np.asarray(cands, np.float64).T
    g0 = stack[:, y0, x0].T @ Wt                               # (n, K) grey of each pair's ends
    g1 = stack[:, y1, x1].T @ Wt
    if clip:
        e = energies_grey(np.clip(g0, 0, 1)[keep] - np.clip(g1, 0, 1)[keep], d[keep])
    else:
        e = energies_grey((g0 - g1)[keep], d[keep])
    if cap is not None:
        oor = 0.5 * (((g0 < 0) | (g0 > 1)).mean(0) + ((g1 < 0) | (g1 > 1)).mean(0))
        ok = oor <= cap
        if not np.any(ok):
            return -oor
        e = np.where(ok, e, -np.inf)
    return e


class LuRT:
    """Callable decolorizer: RGB (uint8 or float in [0,1]) -> grey float in [0,1]."""

    def __init__(self, variant="code"):
        if variant not in VARIANTS:
            raise ValueError(f"variant must be one of {VARIANTS}")
        self.variant = variant
        self.last = None                                       # last chosen weighting

    def __call__(self, rgb):
        img8 = to_uint8(rgb)
        w = GRID[select(img8, self.variant)]
        self.last = w
        g = img8[..., 0] * w[0] + img8[..., 1] * w[1] + img8[..., 2] * w[2]
        return np.clip(np.floor(g + 0.5), 0, 255) / 255.0
