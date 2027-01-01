"""The ONE implementation of the deployed decolorizer.

Every script that runs the method -- training data preparation, evaluation, the latency
benchmark, the live demo on PC / laptop / Raspberry Pi -- goes through this module, so a
change made here is a change everywhere, and the PC and the Pi can never silently disagree.

Pipeline (per frame) of the frozen method:

    frame (uint8 RGB, any size)
      -> cue_stack()      R, G, B (+ chroma_cue(): dominant CIELAB (a*, b*) axis, [0,1])
      -> EnergySelector   Lu et al.'s energy (brief's text) of every prototype on 4,096 pixel
                          pairs of a 64x64 grid; the highest wins           (no network)
      -> smoother         optional temporal smoothing for video   (TemporalSmoother)
      -> fuse()           gray = w_R R + w_G G + w_B B + w_C C     (affine weights, clipped to [0,1])

The path with a learned selector (NumpySelector / TorchSelector: thumbnail() -> Vision
Transformer logits -> arg-max) is kept for the ablation studies. Decolorizer.load() picks the path from the frozen file.

Notes
-----
1. ONE thumbnail function (cv2 INTER_AREA on float32) for training and for every device, so the
   same frame gives a learned selector the same input everywhere.
2. MSR is computed only if a prototype gives it weight (the frozen lists never do).
3. The chroma cue reads uint8 input through a 256-entry lookup table for the sRGB gamma
   curve instead of evaluating x**2.4 per pixel. Same formula, same float64 values --
   bit-identical to cues.opponent_chroma() on uint8 input (checked by the self-test).
4. precision="float32" is an OPTIONAL faster mode (ablation D21). It changes values at the
   ~1e-6 level; whether that ever changes a selection or the E-score is measured, not assumed.
5. fast=True (added after the freeze): the same picks and greys with less arithmetic
   (fastpath.py; exact pruning of the energy, chroma cue in cache-sized blocks). equivalence.py
   checks it on every development and test image. The quality numbers are computed WITHOUT it.
"""
import numpy as np

from color import _srgb_to_linear, _M_RGB2XYZ, _WHITE, _DELTA

CUE_NAMES = ("R", "G", "B", "MSR", "CHROMA")
MSR_COL, CHROMA_COL = 3, 4
BT709 = np.array([0.2126, 0.7152, 0.0722, 0.0, 0.0])
THUMB = 128

# sRGB gamma curve for every possible uint8 value -- identical formula to color.py
_LIN_LUT64 = _srgb_to_linear(np.arange(256, dtype=np.float64) / 255.0)
_LIN_LUT32 = _LIN_LUT64.astype(np.float32)
_M32 = _M_RGB2XYZ.astype(np.float32)
_W32 = _WHITE.astype(np.float32)


# ============================================================================ input
def to_float(img):
    """uint8 (or 0..255 float) -> float64 in [0,1]. Same rule as cues._to_float."""
    img = np.asarray(img)
    if img.dtype == np.uint8 or img.max() > 1.0:
        img = img.astype(np.float64) / 255.0
    return img.astype(np.float64)


def to_uint8(img):
    """float [0,1] -> uint8 (round-half-up), uint8 passes through."""
    img = np.asarray(img)
    if img.dtype == np.uint8:
        return img
    return np.clip(np.floor(np.asarray(img, np.float64) * 255.0 + 0.5), 0, 255).astype(np.uint8)


def thumbnail(img, size=THUMB):
    """The selector's input: size x size x 3 float32 in [0,1], cv2 INTER_AREA.
    Used for training, PC inference and Pi inference alike."""
    import cv2
    img = np.asarray(img)
    x = img.astype(np.float32) / 255.0 if img.dtype == np.uint8 else img.astype(np.float32)
    return cv2.resize(x, (size, size), interpolation=cv2.INTER_AREA)


# ============================================================================ cues
def _ab(img, precision="float64"):
    """CIELAB a*, b* of an RGB image. uint8 input uses the gamma lookup table."""
    img = np.asarray(img)
    if precision == "float32":
        lin = _LIN_LUT32[img] if img.dtype == np.uint8 else \
            _srgb_to_linear(to_float(img)).astype(np.float32)
        xyz = lin @ _M32.T / _W32
        d3 = np.float32(_DELTA ** 3)
        f = np.where(xyz > d3, np.cbrt(xyz),
                     xyz / np.float32(3 * _DELTA ** 2) + np.float32(4.0 / 29.0))
    else:
        lin = _LIN_LUT64[img] if img.dtype == np.uint8 else _srgb_to_linear(to_float(img))
        xyz = lin @ _M_RGB2XYZ.T / _WHITE
        # same values as np.where(xyz > d3, cbrt, linear) without evaluating both branches
        f = np.cbrt(xyz)
        dark = xyz <= _DELTA ** 3
        if dark.any():
            f[dark] = xyz[dark] / (3 * _DELTA ** 2) + 4.0 / 29.0
    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    return 500.0 * (fx - fy), 200.0 * (fy - fz)


def chroma_cue(img, precision="float64", canonical=False, eps=1e-8, exact=False):
    """Dominant opponent-chroma axis (first principal component of (a*, b*)), in [0,1].

    exact=True  : bit-identical to cues.opponent_chroma(img/255) (np.cov route; slower).
    exact=False : same maths with the 2x2 covariance from running sums and the projection
                  done channel-wise -- differs from the exact route only by floating-point
                  summation order (~1e-12), about 4x faster overall. Default.
    """
    a, b = _ab(img, precision)
    H, W = a.shape
    if exact:
        ab = np.stack([a, b], -1).reshape(-1, 2).astype(np.float64, copy=False)
        ab = ab - ab.mean(0)
        cov = np.cov(ab.T) + eps * np.eye(2)
        axis = np.linalg.eigh(cov)[1][:, -1]
        if canonical and axis[int(np.argmax(np.abs(axis)))] < 0:
            axis = -axis
        proj = (ab @ axis).reshape(H, W)
    else:
        a = a.astype(np.float64, copy=False); b = b.astype(np.float64, copy=False)
        da = a - a.mean(); db = b - b.mean()
        n1 = da.size - 1
        saa = float(np.vdot(da, da)) / n1
        sbb = float(np.vdot(db, db)) / n1
        sab = float(np.vdot(da, db)) / n1
        cov = np.array([[saa + eps, sab], [sab, sbb + eps]])
        axis = np.linalg.eigh(cov)[1][:, -1]
        if canonical and axis[int(np.argmax(np.abs(axis)))] < 0:
            axis = -axis
        proj = da * axis[0] + db * axis[1]
    return (proj - proj.min()) / (np.ptp(proj) + eps)


def active_cues(protos5, force_msr=False):
    """Column indices (into R,G,B,MSR,CHROMA) that any prototype actually uses."""
    protos5 = np.asarray(protos5)
    used = [i for i in range(5) if np.any(np.abs(protos5[:, i]) > 0)]
    if force_msr and MSR_COL not in used:
        used = sorted(used + [MSR_COL])
    return used


def cue_stack(img, cols=(0, 1, 2, 4), precision="float64", exact=False):
    """Cue maps for the requested columns of (R,G,B,MSR,CHROMA) -> (k,H,W) float64.

    cols=(0,1,2,3,4), exact=True reproduces cues.cue_bank bit-for-bit."""
    rgb = to_float(img)
    out = []
    for c in cols:
        if c < 3:
            out.append(rgb[..., c])
        elif c == MSR_COL:
            from cues import multiscale_retinex
            out.append(multiscale_retinex(rgb @ np.array([0.2126, 0.7152, 0.0722])))
        elif c == CHROMA_COL:
            src = img if np.asarray(img).dtype == np.uint8 else rgb
            out.append(chroma_cue(src, precision, exact=exact))
    return np.stack(out)


def fuse(stack, w):
    """(k,H,W) cue maps x (k,) weights -> gray HxW in [0,1]. Same arithmetic as cues.fuse_cues."""
    w = np.asarray(w, np.float64)
    if w.ndim == 1:
        w = w[:, None, None]
    return np.clip((stack * w).sum(0), 0.0, 1.0)


# ============================================================================ selectors
def _erf(x):
    s = np.sign(x); x = np.abs(x)
    t = 1.0 / (1.0 + 0.3275911 * x)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t
                - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
    return s * y


def _gelu(x):
    return 0.5 * x * (1.0 + _erf(x / np.sqrt(2.0)))


def _layernorm(x, w, b, eps=1e-5):
    m = x.mean(-1, keepdims=True)
    v = x.var(-1, keepdims=True)
    return (x - m) / np.sqrt(v + eps) * w + b


def _softmax(x, axis=-1):
    x = x - x.max(axis=axis, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=axis, keepdims=True)


def _mha(x, in_w, in_b, out_w, out_b, heads):
    T, D = x.shape
    qkv = x @ in_w.T + in_b
    q, k, v = np.split(qkv, 3, axis=-1)
    hd = D // heads
    q = q.reshape(T, heads, hd).transpose(1, 0, 2)
    k = k.reshape(T, heads, hd).transpose(1, 0, 2)
    v = v.reshape(T, heads, hd).transpose(1, 0, 2)
    att = _softmax((q @ k.transpose(0, 2, 1)) / np.sqrt(hd), axis=-1)
    return (att @ v).transpose(1, 0, 2).reshape(T, D) @ out_w.T + out_b


class NumpySelector:
    """The ViT selector in plain numpy (no PyTorch) -- used on the Pi, and anywhere else."""
    backend = "numpy"

    def __init__(self, npz_path):
        z = np.load(npz_path)
        self.W = {k: z[k] for k in z.files}
        self.protos = np.asarray(self.W["protos"], np.float64)
        K, dim, patch, depth, heads = self.W["_meta"]
        self.dim, self.patch, self.depth, self.heads = int(dim), int(patch), int(depth), int(heads)
        self.img = self.patch * int(np.sqrt(self.W["pos"].shape[1] - 1))
        self.pw = self.W["patch.weight"].reshape(self.dim, -1)
        self.pb = self.W["patch.bias"]
        self.source = str(npz_path)

    def logits(self, thumb):
        p, g, D = self.patch, self.img // self.patch, self.dim
        x = np.asarray(thumb).transpose(2, 0, 1)
        t = x.reshape(3, g, p, g, p).transpose(1, 3, 0, 2, 4).reshape(g * g, -1)
        tok = t @ self.pw.T + self.pb
        tok = np.concatenate([self.W["cls"].reshape(1, D), tok], 0) + self.W["pos"][0]
        for i in range(self.depth):
            pre = f"enc.layers.{i}."
            a = _mha(tok, self.W[pre + "self_attn.in_proj_weight"], self.W[pre + "self_attn.in_proj_bias"],
                     self.W[pre + "self_attn.out_proj.weight"], self.W[pre + "self_attn.out_proj.bias"],
                     self.heads)
            tok = _layernorm(tok + a, self.W[pre + "norm1.weight"], self.W[pre + "norm1.bias"])
            f = _gelu(tok @ self.W[pre + "linear1.weight"].T + self.W[pre + "linear1.bias"])
            f = f @ self.W[pre + "linear2.weight"].T + self.W[pre + "linear2.bias"]
            tok = _layernorm(tok + f, self.W[pre + "norm2.weight"], self.W[pre + "norm2.bias"])
        cls = _layernorm(tok[0], self.W["head.0.weight"], self.W["head.0.bias"])
        return cls @ self.W["head.1.weight"].T + self.W["head.1.bias"]


class TorchSelector:
    """The same ViT through PyTorch (CPU unless device='cuda' is asked for explicitly)."""
    backend = "torch"

    def __init__(self, ckpt, codebook, device="cpu"):
        import torch
        from fusion_vit import FusionSelector, load_state_dict
        self.torch = torch
        self.protos = np.asarray(np.load(codebook)["protos"], np.float64)
        self.model = FusionSelector(len(self.protos)).to(device).eval()
        self.model.load_state_dict(load_state_dict(ckpt, device))
        self.device = device
        self.img = self.model.patch.kernel_size[0] * int(np.sqrt(self.model.pos.shape[1] - 1))
        self.source = f"{ckpt} + {codebook}"

    def logits(self, thumb):
        x = self.torch.from_numpy(np.ascontiguousarray(thumb, np.float32)).permute(2, 0, 1)[None]
        with self.torch.no_grad():
            return self.model(x.to(self.device))[0].float().cpu().numpy()


class EnergySelector:
    """Lu et al.'s energy over the frozen prototype list -- no neural network.

    The frozen file (freeze.py) holds the prototypes (K, 5: R,G,B,MSR,CHROMA) and the rule:
    'lu_brief' = the brief's text (CIELab colour differences, 4,096 random pairs of a 64x64
    grid, sigma 0.05); '_clip' = the energy is computed on the grey clipped to [0, 1]; '_cap'
    (>= 0) excludes prototypes that clip more than that share of the sampled pixels.
    The arithmetic is lu_rt.energy_scores(), the same function the ablations ran (A2, A3)."""
    backend = "lu_energy"

    def __init__(self, npz_path):
        z = np.load(npz_path, allow_pickle=False)
        self.protos = np.asarray(z["protos"], np.float64)
        self.rule = str(z["_rule"])
        if not self.rule.startswith(("lu_code", "lu_brief")):
            raise ValueError(f"unknown selection rule {self.rule!r} in {npz_path}")
        self.variant = self.rule.split("_")[1]
        self.clip = self.rule.endswith("_clip")
        cap = float(z["_cap"]) if "_cap" in z.files else -1.0
        self.cap = None if cap < 0 else cap
        self.img = None                                    # no thumbnail
        self.source = str(npz_path)

    def scores(self, img8, stack, w):
        """Energy of each prototype (rows of w, over the cue maps in `stack`); higher = better."""
        import lu_rt
        e = np.asarray(lu_rt.energy_scores(img8, stack, w, self.variant, clip=self.clip, cap=self.cap), np.float64)
        return np.where(np.isnan(e), -np.inf, e)          # no usable pair (flat frame): prototype 0 = BT.709


def load_selector(spec):
    """'model.npz' -> NumpySelector (ViT) or EnergySelector (frozen energy method, by its
    '_rule' entry);  'model.pt,codebook.npz' -> TorchSelector."""
    spec = str(spec)
    if "," in spec:
        ckpt, cb = [s.strip() for s in spec.split(",", 1)]
        return TorchSelector(ckpt, cb)
    with np.load(spec, allow_pickle=False) as z:
        energy = "_rule" in z.files
    return EnergySelector(spec) if energy else NumpySelector(spec)


# ============================================================================ video
class TemporalSmoother:
    """Stops the selected prototype flickering between near-equal choices on video.

    mode='none'        arg-max per frame (what the still-image results use)
    mode='ema'         arg-max of an exponential moving average of the scores (alpha = memory)
    mode='hysteresis'  switch only when the new winner beats the current one by > margin
    Scores are ViT logits or, for the energy method, Lu's energies. relative=True reads the
    margin as a share of this frame's score range (max - min), so it means the same for both.
    """

    def __init__(self, mode="none", alpha=0.6, margin=0.5, relative=False):
        if mode not in ("none", "ema", "hysteresis"):
            raise ValueError(mode)
        self.mode, self.alpha, self.margin = mode, float(alpha), float(margin)
        self.relative = bool(relative)
        self.reset()

    def reset(self):
        self.state, self.current, self.switches, self.frames = None, None, 0, 0

    def __call__(self, logits):
        logits = np.asarray(logits, np.float64)
        if self.mode == "ema":
            self.state = logits if self.state is None else self.alpha * self.state + (1 - self.alpha) * logits
            j = int(np.argmax(self.state))
        elif self.mode == "hysteresis":
            j = int(np.argmax(logits))
            fin = logits[np.isfinite(logits)]
            m = self.margin * (float(fin.max() - fin.min()) if self.relative and fin.size else 1.0)
            if self.current is not None and j != self.current and \
                    logits[j] - logits[self.current] <= m:
                j = self.current
        else:
            j = int(np.argmax(logits))
        if self.current is not None and j != self.current:
            self.switches += 1
        self.current = j
        self.frames += 1
        return j

    def observe(self, j):
        """Count a choice made without the scores (the fast path; mode 'none' only)."""
        if self.current is not None and j != self.current:
            self.switches += 1
        self.current = j
        self.frames += 1
        return j

    @property
    def switch_rate(self):
        """Prototype changes per 100 frames."""
        return 100.0 * self.switches / max(1, self.frames - 1)


# ============================================================================ decolorizer
class Decolorizer:
    """frame -> gray, the deployed method.

        dec = Decolorizer.load("models/final_np.npz")            # the frozen method
        dec = Decolorizer.load("fusion_vit_np.npz")                     # numpy ViT selector
        dec = Decolorizer.load("fusion_vit.pt,codebook.npz")            # PyTorch ViT selector
        gray = dec(frame_uint8_rgb)          # HxW float64 in [0,1]

    Attributes for display code: .protos, .img, .last_prototype,
    ._logits(thumb), .all_prototypes(img).
    """

    def __init__(self, selector, smoother=None, precision="float64", force_msr=False, fast=False):
        self.selector = selector
        self.protos = selector.protos                       # (K,5): R,G,B,MSR,CHROMA
        self.img = selector.img
        self.cols = active_cues(self.protos, force_msr)
        self.w = self.protos[:, self.cols]                  # (K, k) weights for the used cues
        self.smoother = smoother or TemporalSmoother("none")
        self.precision = precision
        self.energy = getattr(selector, "backend", "") == "lu_energy"
        self.last_prototype = None
        self.last_logits = None                             # ViT logits, or Lu's energies
        self.fast = self._fast_path() if fast else None      # None: the original arithmetic

    @classmethod
    def load(cls, spec, **kw):
        return cls(load_selector(spec), **kw)

    def _fast_path(self):
        """fastpath.Fast when it gives this configuration's exact outputs, else None."""
        s = self.selector
        if not (self.energy and s.rule == "lu_brief" and s.cap is None and self.precision == "float64"
                and self.smoother.mode == "none" and list(self.cols) in ([0, 1, 2], [0, 1, 2, CHROMA_COL])):
            return None
        import fastpath
        return fastpath.Fast(self.w, CHROMA_COL in self.cols)

    @property
    def cue_names(self):
        return [CUE_NAMES[c] for c in self.cols]

    def describe(self):
        msr = "MSR computed" if MSR_COL in self.cols else "MSR not computed (no prototype uses it)"
        if self.energy:
            s = self.selector
            how = (f"Lu's energy ({s.variant}{', on the clipped grey' if s.clip else ''}"
                   f"{f', clipping cap {s.cap:g}' if s.cap is not None else ''})")
            return (f"{how} over {len(self.protos)} prototypes, cues {'+'.join(self.cue_names)} ({msr}), "
                    f"no thumbnail, {self.precision}, smoothing={self.smoother.mode}, "
                    f"{'fast path' if self.fast else 'reference path'}")
        return (f"{self.selector.backend} selector, {len(self.protos)} prototypes, cues "
                f"{'+'.join(self.cue_names)} ({msr}), thumbnail {self.img}px INTER_AREA, "
                f"{self.precision}, smoothing={self.smoother.mode}")

    # stages ------------------------------------------------------------------
    def _logits(self, thumb):
        return self.selector.logits(thumb)

    def select(self, img, stack=None):
        """Index of the prototype for this frame. The energy method reads the cue maps; pass
        them as `stack` when they are already computed (they are not computed twice)."""
        if self.energy:
            if stack is None:
                stack = self.cues(img)
            self.last_logits = self.selector.scores(to_uint8(img), stack, self.w)
        else:
            self.last_logits = self.selector.logits(thumbnail(img, self.img))
        self.last_prototype = self.smoother(self.last_logits)
        return self.last_prototype

    def cues(self, img):
        return cue_stack(img, self.cols, self.precision)

    def __call__(self, img):
        if self.fast is not None and getattr(img, "dtype", None) == np.uint8:
            img = np.ascontiguousarray(img)
            cm = self.fast.cues(img, chroma_cue)
            self.last_prototype = self.smoother.observe(self.fast.select(img, cm))
            self.last_logits = None                          # the pruned search does not score every prototype
            return self.fast.fuse(img, cm, self.last_prototype)
        if self.energy:
            cu = self.cues(img)
            return fuse(cu, self.w[self.select(img, cu)])
        j = self.select(img)
        return fuse(self.cues(img), self.w[j])

    def all_prototypes(self, img):
        """Every prototype fused from ONE set of cue maps, plus the selected index."""
        cu = self.cues(img)
        j = self.select(img, cu) if self.energy else self.select(img)
        return [fuse(cu, w) for w in self.w], j

    def stage_fns(self, frames):
        """(name, fn, inputs) for timing each stage on its own (bench_pipeline.py)."""
        if self.fast is not None:
            import copy
            F, trip = self.fast, []
            u8 = [np.ascontiguousarray(to_uint8(f)) for f in frames]
            for f in u8:                                     # every frame keeps its own chroma buffers
                g = copy.copy(F)
                g._ab = g._p = None
                cm = g.cues(f, chroma_cue)
                trip.append((f, cm, F.select(f, cm)))
            return ([("cue_bank", lambda f: F.cues(f, chroma_cue), u8)] if F.has_c else []) + [
                ("selector", lambda a: F.select(a[0], a[1]), trip),
                ("fuse", lambda a: F.fuse(*a), trip)]
        if self.energy:
            cus = [self.cues(f) for f in frames]
            u8 = [to_uint8(f) for f in frames]
            pick = lambda a: int(np.argmax(self.selector.scores(a[0], a[1], self.w)))
            js = [pick(a) for a in zip(u8, cus)]
            return [
                ("cue_bank", self.cues, frames),
                ("selector", pick, list(zip(u8, cus))),
                ("fuse", lambda a: fuse(a[0], self.w[a[1]]), list(zip(cus, js))),
            ]
        thumbs = [thumbnail(f, self.img) for f in frames]
        js = [int(np.argmax(self.selector.logits(t))) for t in thumbs]
        cus = [self.cues(f) for f in frames]
        return [
            ("thumbnail", lambda f: thumbnail(f, self.img), frames),
            ("selector", lambda t: int(np.argmax(self.selector.logits(t))), thumbs),
            ("cue_bank", self.cues, frames),
            ("fuse", lambda a: fuse(a[0], self.w[a[1]]), list(zip(cus, js))),
        ]
