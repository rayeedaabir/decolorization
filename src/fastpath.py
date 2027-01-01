"""fastpath.py -- the frozen method, same picks and same greys, less arithmetic.

Nothing about the method changes: same prototypes, same pixel pairs, same energy, same chroma
cue. Only the order and the amount of arithmetic differ. The rule it has to meet,
checked on every development and test image by equivalence.py:

    the chosen prototype is identical, and the grey differs by at most 1e-9.

1. Selection. Lu's energy of prototype k is  E_k = L_k - Q_k  with
       Q_k = mean ((|dg| - d) / s)^2          cheap: a quadratic form and one dot product
       L_k = mean log(1 + exp(-4 |dg| d / s^2))   expensive: exp and log per pair and prototype
   and every term of L_k lies in (0, log 2]. So
     a. compute Q for all K; a prototype whose best case (log 2 - Q_k) is below another's worst
        case (0 - Q_j) cannot win and is dropped;
     b. bound L_k from both sides for the rest with a table of log(1 + exp(-x)) (the function
        decreases, so the two edges of a table cell enclose it) and drop again;
     c. if more than one is left, score those with lu_rt.energies(), the original function.
   The bounds are widened by more than the largest float32 rounding error, so a pruned prototype can
   not be the winner. This is exact pruning, not an approximation.
2. Colour differences: CIELab of the 4,096 grid pixels once (the pairs reuse them).
3. Chroma cue: worked through in blocks that stay in the CPU's cache; the cube root is a bit-level
   first guess refined by Halley steps to float64 precision where NumPy's own is slower.
   Images with (almost) no colour, where the axis is numerically undefined, go to the original
   function, so they are identical too.
4. Fusion straight from the uint8 frame; no stack of float64 cue maps.

LuRTFast runs Lu et al.'s own real-time method, brief form, through the same code: their 66 weightings
instead of our 96. Without it the timing table would compare optimised code with a method in plain NumPy. Same pick as lu_rt.py; the grey is the one before lu_rt.py's rounding to 8 bits.

Used by pipeline.Decolorizer(fast=True) when it applies: a frozen lu_brief file without clipping
options, uint8 RGB input, float64 precision, R/G/B(/CHROMA) cues, no temporal smoothing (smoothing
needs every prototype's score). In every other case the original code runs.
"""
import cv2
import numpy as np

import lu_rt
from color import _srgb_to_linear, _M_RGB2XYZ, _WHITE, _DELTA

BLOCK = 8192                                      # pixels per block (fits the L2 cache of a Pi 5 too)
_S = lu_rt.SIGMA
_LOG2 = float(np.log(2.0))

_LIN = _srgb_to_linear(np.arange(256, dtype=np.float64) / 255.0)       # sRGB gamma of every uint8 value
_D3 = _DELTA ** 3
_LS, _LO = 1.0 / (3 * _DELTA ** 2), 4.0 / 29.0

# log(1 + exp(-x)) at the edges of cells of width 1/_TW; x >= _TX is the last cell, [_TX, inf)
_TW, _TX = 256, 24
_EDGE = np.log1p(np.exp(-np.arange(_TX * _TW + 1) / _TW))
_UP = np.append(_EDGE[:-1], _EDGE[-1]).astype(np.float32)             # upper bound: the cell's left edge
_WIDTH = np.append(_EDGE[:-1] - _EDGE[1:], _EDGE[-1]).astype(np.float32)

_PLANS = {}


def _plan(H, W):
    """Grid pixels and pair indices of lu_rt._pairs_brief for one image size (built once)."""
    key = (int(H), int(W))
    if key not in _PLANS:
        xs, ys = lu_rt._centres(64, W), lu_rt._centres(64, H)
        gx, gy = np.repeat(xs, 64), np.tile(ys, 64)
        ij = np.random.default_rng(lu_rt.SEED).integers(0, 64 * 64, size=(64 * 64, 2))
        _PLANS[key] = (gy * W + gx, ij[:, 0], ij[:, 1])
    return _PLANS[key]


def _cbrt(x):
    """Cube root of positive float64 values to float64 precision (relative error < 1e-15)."""
    f = x.astype(np.float32)
    i = f.view(np.int32) // 3
    i += 0x2A5137A0                               # first guess from the exponent bits, about 3 %
    y = i.view(np.float32)
    y3 = y * y * y
    y = y * (y3 + f + f) / (y3 + y3 + f)          # Halley in float32: about 1e-5
    y = y.astype(np.float64)
    y3 = y * y
    y3 *= y
    n = y3 + x
    n += x
    y3 += y3
    y3 += x
    n /= y3
    n *= y                                        # Halley in float64: below 1e-14
    return n


def _choose_cbrt():
    """np.cbrt is vectorised in some NumPy builds (Linux x86) and a scalar C call in others; both
    routes are accurate to about 1e-15, so take the faster one on this machine (timed once, 2 ms)."""
    import time
    x = np.linspace(1e-3, 1.0, 3 * BLOCK)
    best = []
    for f in (np.cbrt, _cbrt):
        f(x)
        t = []
        for _ in range(5):
            t0 = time.perf_counter()
            f(x)
            t.append(time.perf_counter() - t0)
        best.append(min(t))
    return np.cbrt if best[0] <= best[1] else _cbrt


CBRT = _choose_cbrt()
_LIN3 = np.repeat(_LIN[None, :, None], 3, 2)                          # OpenCV table, 3 channels
_XYZ = _M_RGB2XYZ / _WHITE[:, None]
_AB = np.array([[500.0, -500.0, 0.0], [0.0, 200.0, -200.0]])


def _fxyz(px):
    """CIELab's f() of (X/Xn, Y/Yn, Z/Zn) for uint8 pixels (n, 3) -> (1, n, 3) float64."""
    v = cv2.transform(cv2.LUT(px[None], _LIN3), _XYZ)
    dark = v <= _D3
    if dark.any():
        lin = v[dark] * _LS + _LO
        np.maximum(v, 1e-30, out=v)
        v = CBRT(v)
        v[dark] = lin
        return v
    return CBRT(v)


class ChromaMap:
    """The chroma cue of a frame as (proj - lo) * scale, kept unnormalised until fusion."""
    __slots__ = ("proj", "lo", "scale")

    def __init__(self, proj, lo, scale):
        self.proj, self.lo, self.scale = proj, lo, scale

    def at(self, idx):
        return (self.proj[idx] - self.lo) * self.scale


def chroma(px, grid_idx, work, eps=1e-8):
    """ChromaMap of the uint8 pixels (n, 3), or None when the axis is numerically undefined."""
    n = len(px)
    AB = work.buffers(n)
    a0, b0 = cv2.transform(_fxyz(px[grid_idx]), _AB)[0].mean(0)      # shift by nearly the mean: moments
    T = np.column_stack([_AB, [-a0, -b0]])                           # without cancellation, in one pass
    sa = sb = saa = sbb = sab = 0.0
    for s in range(0, n, BLOCK):
        ab = cv2.transform(_fxyz(px[s:s + BLOCK]), T)[0]
        AB[s:s + BLOCK] = ab
        t = ab.sum(0)
        sa += float(t[0]); sb += float(t[1])
        m = ab.T @ ab
        saa += float(m[0, 0]); sbb += float(m[1, 1]); sab += float(m[0, 1])
    ma, mb, n1 = sa / n, sb / n, n - 1
    caa, cbb, cab = (saa - n * ma * ma) / n1, (sbb - n * mb * mb) / n1, (sab - n * ma * mb) / n1
    ev, vec = np.linalg.eigh(np.array([[caa + eps, cab], [cab, cbb + eps]]))
    if ev[1] < 1e-4 or ev[1] - ev[0] < 1e-6 * ev[1]:
        return None
    u, v = float(vec[0, 1]), float(vec[1, 1])
    P = work.projection(n)
    lo, hi = np.inf, -np.inf
    axis = np.array([[u, v]])
    for s in range(0, n, BLOCK):
        p = cv2.transform(AB[None, s:s + BLOCK], axis).ravel()
        P[s:s + BLOCK] = p
        lo, hi = min(lo, float(p.min())), max(hi, float(p.max()))
    return ChromaMap(P, lo, 1.0 / (hi - lo + eps))


def pick(diff, d, W, Wf):
    """Index of the prototype with the highest Lu energy: arg-max of lu_rt.energies(diff, d, W)."""
    n = len(d)
    b = (d / _S).astype(np.float32)
    A = diff.astype(np.float32) @ Wf                   # (n, K): dg / sigma
    np.abs(A, out=A)
    M = diff.T @ diff / (n * _S * _S)
    cross = 2.0 * (b @ A).astype(np.float64) / n
    # -Q + mean(b^2): the constant is the same for every prototype, so it is left out
    q = cross - ((W @ M) * W).sum(1)
    err = 5e-4 * cross + 1e-6                          # above n * eps(float32) * sum of the terms
    keep = np.flatnonzero(q + err + _LOG2 >= (q - err).max())
    if len(keep) == 1:
        return int(keep[0])
    X = A[:, keep]
    X *= (4.0 * _TW) * b[:, None]
    np.minimum(X, np.float32(_TX * _TW), out=X)
    c = X.astype(np.intp)
    up = _UP.take(c).mean(0, dtype=np.float64)
    low = up - _WIDTH.take(c).mean(0, dtype=np.float64)
    # x carries a relative float32 error below 1e-5; |d/dx log(1 + e^-x)| * x < 0.28
    e2 = err[keep] + 1e-4
    k2 = keep[q[keep] + up + e2 >= (q[keep] + low - e2).max()]
    if len(k2) == 1:
        return int(k2[0])
    return int(k2[np.argmax(lu_rt.energies(diff, d, W[k2]))])


class Fast:
    """Fast selection and fusion for one frozen energy file (built by pipeline.Decolorizer)."""

    def __init__(self, w, chroma_col):
        """w: (K, k) weights over the used cues R, G, B (, CHROMA)."""
        self.w = np.asarray(w, np.float64)
        self.has_c = bool(chroma_col)
        self.wf = (self.w.T / _S).astype(np.float32)
        self.ramp = np.arange(256, dtype=np.float64) / 255.0
        self._ab = self._p = None

    def buffers(self, n):
        if self._ab is None or len(self._ab) != n:
            self._ab = np.empty((n, 2))
        return self._ab

    def projection(self, n):
        if self._p is None or len(self._p) != n:
            self._p = np.empty(n)
        return self._p

    def cues(self, img, reference_chroma):
        """The chroma map (None for the RGB-only variant)."""
        if not self.has_c:
            return None
        px = img.reshape(-1, 3)
        cm = chroma(px, _plan(*img.shape[:2])[0], self)
        if cm is None:
            cm = ChromaMap(reference_chroma(img).reshape(-1), 0.0, 1.0)
        return cm

    def select(self, img, cm):
        idx, i, j = _plan(*img.shape[:2])
        c = img.reshape(-1, 3)[idx].astype(np.float64) / 255.0
        lab = lu_rt._lab(c)
        d = np.sqrt(((lab[i] - lab[j]) ** 2).sum(1)) / 100.0
        s = c if cm is None else np.column_stack([c, cm.at(idx)])
        return pick(s[i] - s[j], d, self.w, self.wf)

    def fuse(self, img, cm, k):
        w = self.w[k]
        px = img.reshape(-1, 3)
        out = np.empty(len(px))
        lut = np.ascontiguousarray(self.ramp[:, None] * w[None, :3])[None]
        one = np.ones((1, 3))
        if cm is not None:
            wc = w[3] * cm.scale
            c0 = w[3] * cm.lo * cm.scale
        for s in range(0, len(px), BLOCK):
            v = cv2.transform(cv2.LUT(px[None, s:s + BLOCK], lut), one).ravel()
            if cm is not None:
                v += cm.proj[s:s + BLOCK] * wc
                v -= c0
            np.maximum(v, 0.0, out=v)
            np.minimum(v, 1.0, out=out[s:s + BLOCK])
        return out.reshape(img.shape[:2])


class LuRTFast:
    """Lu et al.'s real-time method (brief form) with fastpath's arithmetic; for the timing table."""

    def __init__(self):
        self.fast, self.last = Fast(lu_rt.GRID, False), None

    def __call__(self, rgb):
        img = np.ascontiguousarray(lu_rt.to_uint8(rgb))
        k = self.fast.select(img, None)
        self.last = lu_rt.GRID[k]
        return self.fast.fuse(img, None, k)
