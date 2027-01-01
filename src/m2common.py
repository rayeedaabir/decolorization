"""m2common.py -- shared core of the training and evaluation code.

Everything the codebook, selector, ablation and generalization scripts have in common, in
one place, so the ablations, G1/G2 and the final model are all computed the same way:

  * the development pool (splits/dev_pool.txt), its sources (UCM / AID / DIV2K) and the
    per-seed 75/25 split, stratified by source;
  * a decoded-image cache: every pool image once at 256x256 uint8 (the same resize as the
    oracle search), with a pixel-hash check that no test-benchmark image is in the pool;
  * the deployed thumbnail (pipeline.thumbnail: cv2 INTER_AREA) for selector training;
  * cue maps through pipeline.cue_stack (the code the devices run), plus the INVCHROMA cue
    (1 - CHROMA) needed only by two arms of ablation D1;
  * scoring: the quick metric (tau 5..40 step 5, 2500 pairs: what prototypes are trained
    on), the full metric (tau 1..40, 4000 pairs, seed 0: what is reported) and CCPR-iso
    (dL* <= 2, 200 000 pairs), each identical to metrics.py, built once per image;
  * oracle targets with the BT.709 safeguard: an oracle can never score below BT.709
    (the search alone ends a hair below it on 1.1 % of the pool);
  * a process pool that uses the cores device.py allows (1 thread per worker).

Nothing here imports torch, so worker processes start fast on Windows.
"""
import csv
import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np

import paths
import pipeline
from fast_metrics import ContrastScorer

# Chroma-cue variants for ablations D2 (axis definition), D3 (colour space) and D4
# (normalisation). Only CHROMA is deployed; the variants exist for the ablations.
CHROMA_VARIANTS = ("CH_A", "CH_B", "CH_MAG", "PCA2", "CB", "CR",
                   "CH_OKLAB", "CH_LUV", "CH_YCC", "CH_P99", "CH_FIX")
CUE_ALL = ("R", "G", "B", "MSR", "CHROMA", "INVCHROMA") + CHROMA_VARIANTS
SCREENS = {"q5_2500": dict(taus=range(5, 41, 5), n_pairs=2500),        # reference (D7)
           "q5_10000": dict(taus=range(5, 41, 5), n_pairs=10000),
           "q1_2500": dict(taus=range(1, 41), n_pairs=2500),
           "full": dict(taus=range(1, 41), n_pairs=4000)}
CONSTRAINTS = ("simplex", "stretch", "affine", "affine_stretch")       # D5; affine_stretch: A2
AFFINE = ("affine", "affine_stretch")                                   # sum 1, negative weights allowed
STRETCHED = ("stretch", "affine_stretch")                               # fused grey min-max stretched to [0,1]
REF_CUES = ("R", "G", "B", "CHROMA")
BT709_RGB = (0.2126, 0.7152, 0.0722)
QUICK = dict(taus=range(5, 41, 5), n_pairs=2500)      # screening metric (prototype scores)
FULL = dict(taus=range(1, 41), n_pairs=4000)          # reported metric
ISO = dict(taus=range(1, 41), n_pairs=200_000, dL=2.0, min_count=50)
SIZE = 256                                            # development resolution (plan R8)
SOURCES = ("UCM", "AID", "DIV2K")


# ============================================================================ cue specs
def parse_cues(spec):
    """'R,G,B,CHROMA' (or a list) -> canonical tuple of cue names."""
    if isinstance(spec, (list, tuple)):
        names = [str(s).strip().upper() for s in spec]
    else:
        names = [t.strip().upper() for t in str(spec).replace("+", ",").split(",") if t.strip()]
    bad = [n for n in names if n not in CUE_ALL]
    if bad or not names:
        raise ValueError(f"unknown cue(s) {bad}; choose from {CUE_ALL}")
    if not all(c in names for c in ("R", "G", "B")):
        raise ValueError("every cue bank must contain R, G and B (BT.709 is built from them)")
    return tuple(c for c in CUE_ALL if c in names)


def cue_tag(cues):
    base = {"R": "r", "G": "g", "B": "b", "MSR": "m", "CHROMA": "c", "INVCHROMA": "i"}
    return "".join(base.get(c, "_" + c.lower()) for c in cues)


def bt709_weights(cues):
    w = np.zeros(len(cues))
    for c, v in zip(("R", "G", "B"), BT709_RGB):
        w[cues.index(c)] = v
    return w


def to5(protos, cues):
    """(K, len(cues)) -> (K, 5) over R,G,B,MSR,CHROMA for pipeline.py; None if INVCHROMA used."""
    protos = np.asarray(protos, float)
    out = np.zeros((len(protos), 5))
    for j, c in enumerate(cues):
        if c not in pipeline.CUE_NAMES:
            if np.any(np.abs(protos[:, j]) > 0):
                return None
            continue
        out[:, pipeline.CUE_NAMES.index(c)] = protos[:, j]
    return out


# ---------------------------------------------------------------------------- chroma variants
_OK_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                   [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]])
_OK_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                   [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]])
FIX_RANGE = 150.0         # CH_FIX: projection mapped from [-150, 150] (covers the sRGB gamut)


def _minmax(x, eps=1e-8):
    return (x - x.min()) / (np.ptp(x) + eps)


def _axis_proj(u, v, eps=1e-8, centre=True):
    """Projection on the leading eigenvector of the (u, v) covariance (as pipeline.chroma_cue)."""
    du, dv = u - u.mean(), v - v.mean()
    n1 = du.size - 1
    cov = np.array([[np.vdot(du, du) / n1 + eps, np.vdot(du, dv) / n1],
                    [np.vdot(du, dv) / n1, np.vdot(dv, dv) / n1 + eps]])
    ax = np.linalg.eigh(cov)[1][:, -1]
    return (du * ax[0] + dv * ax[1]) if centre else (u * ax[0] + v * ax[1])


def chroma_variant(img_u8, name):
    """One alternative chroma cue in [0,1] (ablations D2-D4; float64)."""
    img = np.asarray(img_u8)
    if name in ("CH_A", "CH_B", "CH_MAG", "CH_P99", "CH_FIX"):
        a, b = pipeline._ab(img)
        if name == "CH_A":
            return _minmax(a)
        if name == "CH_B":
            return _minmax(b)
        if name == "CH_MAG":
            return _minmax(np.hypot(a, b))
        if name == "CH_P99":
            p = _axis_proj(a, b)
            lo, hi = np.percentile(p, [1, 99])
            return np.clip((p - lo) / (hi - lo + 1e-8), 0, 1)
        p = _axis_proj(a, b, centre=False)                     # CH_FIX: no per-image stretch
        return np.clip(p / (2 * FIX_RANGE) + 0.5, 0, 1)
    rgb = img.astype(np.float64) / 255.0
    if name == "PCA2":
        X = rgb.reshape(-1, 3)
        X = X - X.mean(0)
        vec = np.linalg.eigh(np.cov(X.T))[1][:, -2]            # second principal component
        return _minmax((X @ vec).reshape(img.shape[:2]))
    y = rgb @ np.array(BT709_RGB)
    cb, cr = (rgb[..., 2] - y) / 1.8556, (rgb[..., 0] - y) / 1.5748
    if name == "CB":
        return _minmax(cb)
    if name == "CR":
        return _minmax(cr)
    if name == "CH_YCC":
        return _minmax(_axis_proj(cb, cr))
    from color import _srgb_to_linear, _M_RGB2XYZ, _WHITE
    lin = _srgb_to_linear(rgb)
    if name == "CH_OKLAB":
        lms = np.cbrt(lin @ _OK_M1.T)
        lab = lms @ _OK_M2.T
        return _minmax(_axis_proj(lab[..., 1], lab[..., 2]))
    if name == "CH_LUV":
        xyz = lin @ _M_RGB2XYZ.T
        X, Y, Z = xyz[..., 0], xyz[..., 1], xyz[..., 2]
        den = X + 15 * Y + 3 * Z + 1e-12
        wn = _WHITE
        dn = wn[0] + 15 * wn[1] + 3 * wn[2]
        un, vn = 4 * wn[0] / dn, 9 * wn[1] / dn
        yr = Y / wn[1]
        L = np.where(yr > (6 / 29) ** 3, 116 * np.cbrt(yr) - 16, (29 / 3) ** 3 * yr)
        u, v = 13 * L * (4 * X / den - un), 13 * L * (9 * Y / den - vn)
        return _minmax(_axis_proj(u, v))
    raise ValueError(name)


def cue_maps(img_u8, cues, precision="float64"):
    """(k, H, W) cue maps in [0,1], through pipeline.cue_stack (the deployed code)."""
    base = [pipeline.CUE_NAMES.index(c) for c in cues if c in pipeline.CUE_NAMES]
    need_c = "INVCHROMA" in cues and "CHROMA" not in cues
    cols = sorted(set(base + ([pipeline.CHROMA_COL] if need_c else [])))
    st = pipeline.cue_stack(img_u8, tuple(cols), precision)
    by = {pipeline.CUE_NAMES[c]: st[i] for i, c in enumerate(cols)}
    if "INVCHROMA" in cues:
        by["INVCHROMA"] = 1.0 - by["CHROMA"]
    for c in cues:
        if c in CHROMA_VARIANTS:
            by[c] = chroma_variant(img_u8, c)
    return np.stack([by[c] for c in cues])


# ============================================================================ metrics
class IsoScorer:
    """metrics.isoluminant_ccpr with the rgb-only work done once (identical results)."""

    def __init__(self, rgb, taus=range(1, 41), n_pairs=200_000, dL=2.0, min_count=50, seed=0, lum="L"):
        """lum='L': pairs with |dL*| <= dL (metrics.isoluminant_ccpr); lum='Y709': pairs whose
        BT.709 luma (0-100) differs by <= dL instead (plan E2)."""
        from color import srgb_to_lab
        rgb = np.asarray(rgb, np.float64)
        if rgb.max() > 1.0:
            rgb = rgb / 255.0
        lab = srgb_to_lab(rgb).reshape(-1, 3)
        n = lab.shape[0]
        self.n_pixels = n
        rng = np.random.default_rng(seed)
        L = lab[:, 0] if lum == "L" else (rgb.reshape(-1, 3) @ np.array(BT709_RGB)) * 100.0
        self.y709 = (rgb.reshape(-1, 3) @ np.array(BT709_RGB)) * 100.0
        order = np.argsort(L, kind="stable")
        Ls = L[order]
        a_pos = rng.integers(0, n, size=n_pairs)
        lo = np.searchsorted(Ls, Ls[a_pos] - dL, side="left")
        hi = np.searchsorted(Ls, Ls[a_pos] + dL, side="right")
        span = np.maximum(hi - lo, 1)
        b_pos = lo + (rng.random(n_pairs) * span).astype(np.int64)
        b_pos = np.clip(b_pos, 0, n - 1)
        i, j = order[a_pos], order[b_pos]
        keep = i != j
        self.i, self.j = i[keep], j[keep]
        self.n_pairs = int(len(self.i))
        d_chroma = np.linalg.norm(lab[self.i, 1:] - lab[self.j, 1:], axis=1)
        self.masks = []
        for t in taus:
            om = d_chroma >= t
            self.masks.append((t, om if int(om.sum()) >= min_count else None))

    def ccpr_iso(self, gray):
        if self.n_pairs == 0:
            return float("nan")
        g = np.clip(np.asarray(gray, np.float64), 0, 1).reshape(-1) * 100.0
        d_gray = np.abs(g[self.i] - g[self.j])
        vals = np.array([float((d_gray[om] >= t).mean()) if om is not None else np.nan
                         for t, om in self.masks], float)
        return float("nan") if np.all(np.isnan(vals)) else float(np.nanmean(vals))


class ImageScorer:
    """Cue maps + scorers of ONE image, built once, then any weighting scored cheaply."""

    def __init__(self, img_u8, cues, quick=True, full=True, iso=True, precision="float64",
                 mode="clip", screen="q5_2500"):
        self.stack = cue_maps(img_u8, cues, precision)
        self.mode = mode
        rgb = np.asarray(img_u8, np.float64) / 255.0
        self.q = ContrastScorer(rgb, **SCREENS[screen]) if quick else None
        self.f = ContrastScorer(rgb, **FULL) if full else None
        self.iso = IsoScorer(rgb, **ISO) if iso else None

    def gray(self, w):
        """mode 'clip': the deployed fusion (clipped weighted sum; simplex and affine weights);
        mode 'stretch': weighted sum min-max stretched to [0,1] (D5, no sum-to-one)."""
        if self.mode == "stretch":
            raw = (self.stack * np.asarray(w, float)[:, None, None]).sum(0)
            return (raw - raw.min()) / (np.ptp(raw) + 1e-8)
        return pipeline.fuse(self.stack, w)

    def out_of_range(self, w):
        raw = (self.stack * np.asarray(w, float)[:, None, None]).sum(0)
        return float(np.mean((raw < 0) | (raw > 1)) * 100)

    def quick(self, w):
        return self.q.E(self.gray(w))

    def full(self, w):
        g = self.gray(w)
        s = self.f.scores(g)
        s["CCPR_iso"] = self.iso.ccpr_iso(g) if self.iso is not None else float("nan")
        s["OOR"] = self.out_of_range(w) if self.mode == "clip" else 0.0
        return s


# ============================================================================ pool + data
def norm_path(p):
    return str(p).replace("/", "\\").strip().lower()


def source_of(p):
    parts = str(p).replace("/", "\\").split("\\")
    return parts[1] if len(parts) > 1 and parts[0].lower() == "data" else parts[0]


def read_list(path):
    with open(path, encoding="utf-8") as fh:
        return [l.strip() for l in fh if l.strip() and not l.startswith("#")]


def abspath(p):
    p = Path(str(p).replace("\\", os.sep))
    return p if p.is_absolute() else paths.ROOT / p


def load256(path, size=SIZE):
    """Same decode + resize as cue_search.load (PIL default filter), kept as uint8."""
    from PIL import Image
    with Image.open(abspath(path)) as im:
        return np.asarray(im.convert("RGB").resize((size, size)), np.uint8)


def pixel_hash_file(path):
    """Identical to build_splits.pixel_hash (decoded RGB pixels + shape)."""
    from PIL import Image
    with Image.open(abspath(path)) as im:
        a = np.asarray(im.convert("RGB"), np.uint8)
    h = hashlib.sha1(np.array(a.shape, np.int64).tobytes())
    h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def list_key(items):
    return hashlib.sha1("\n".join(norm_path(p) for p in items).encode()).hexdigest()[:10]


def _cache_job(args):
    path, check_hash = args
    img = load256(path)
    return img, (pixel_hash_file(path) if check_hash else "")


class Pool:
    """A list of images (the dev pool, or a test set) with its 256-px decoded cache."""

    def __init__(self, items, name="dev", workers=1, exclusion=None, allow_test=False):
        self.paths = list(items)
        self.name = name
        self.src = np.array([source_of(p) for p in self.paths])
        self.key = list_key(self.paths)
        d = paths.ensure(paths.RUN_CACHE)
        self.img_file = d / f"{name}_{self.key}_img{SIZE}.npy"
        meta_file = d / f"{name}_{self.key}_meta.json"
        if not (self.img_file.exists() and meta_file.exists()):
            print(f"[cache] decoding {len(self.paths)} images once -> {paths.rel(self.img_file)}")
            t0 = time.perf_counter()
            jobs = [(str(abspath(p)), exclusion is not None) for p in self.paths]
            out = np.lib.format.open_memmap(self.img_file, "w+", np.uint8, (len(self.paths), SIZE, SIZE, 3))
            hashes = []
            for k, (img, h) in enumerate(pmap(_cache_job, jobs, workers, "decode", chunksize=8)):
                out[k] = img
                hashes.append(h)
            out.flush()
            del out
            leaked = []
            if exclusion is not None and not allow_test:
                leaked = [p for p, h in zip(self.paths, hashes) if h in exclusion]
            write_json(meta_file, {"paths": self.paths, "sha1": hashes, "leaked": leaked,
                                   "made": time.strftime("%Y-%m-%d %H:%M")})
            print(f"[cache] done in {time.perf_counter() - t0:.0f} s")
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        if meta.get("leaked"):
            raise SystemExit(f"STOP: {len(meta['leaked'])} pool image(s) are test-benchmark images "
                             f"(pixel hash): {meta['leaked'][:3]} ...")
        self.checked = bool(meta.get("sha1")) and bool(meta["sha1"][0])
        self.imgs = np.load(self.img_file, mmap_mode="r")

    def __len__(self):
        return len(self.paths)

    def thumbs(self, size=pipeline.THUMB):
        """(N, 3, s, s) float32 deployed thumbnails, cached on disk."""
        f = self.img_file.with_name(self.img_file.name.replace(f"_img{SIZE}.npy", f"_thumb{size}.npy"))
        if not f.exists():
            t = np.stack([pipeline.thumbnail(self.imgs[i], size).transpose(2, 0, 1)
                          for i in range(len(self))]).astype(np.float32)
            np.save(f, t)
        return np.load(f)


def load_exclusion(path):
    """sha1 set from splits/exclude_test_benchmarks.txt (same file build_splits wrote)."""
    out = set()
    for line in read_list(path):
        out.add(line.split("\t")[0].strip())
    return out


def dev_pool(workers=1, check=True):
    excl = load_exclusion(paths.SPLITS / "exclude_test_benchmarks.txt") if check else None
    return Pool(read_list(paths.SPLITS / "dev_pool.txt"), "dev", workers, excl)


# ============================================================================ targets
def load_targets(csv_path, pool, cues, constraint="simplex"):
    """Oracle targets aligned to pool order -> dict(W, E_fixed, E_oracle, kept_bt709).

    BT.709 safeguard: where the searched optimum scores below BT.709 on the full metric,
    the oracle IS BT.709 (weights and E)."""
    rows = {}
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows[norm_path(r["path"])] = r
    miss = [p for p in pool.paths if norm_path(p) not in rows]
    if miss:
        raise SystemExit(f"{len(miss)} pool images have no target in {csv_path} (e.g. {miss[0]}); "
                         f"run targets_v2.py for this cue bank")
    n, k = len(pool), len(cues)
    W = np.zeros((n, k))
    ef, eo = np.zeros(n), np.zeros(n)
    for i, p in enumerate(pool.paths):
        r = rows[norm_path(p)]
        for j, c in enumerate(cues):
            W[i, j] = float(r.get(f"w_{c}", 0.0) or 0.0)
        other = sum(float(v or 0) for key, v in r.items()
                    if key.startswith("w_") and key[2:] not in cues)
        if other > 1e-6:
            raise SystemExit(f"{csv_path}: image {p} gives weight to a cue outside {cues}; "
                             f"these targets belong to another cue bank")
        ef[i], eo[i] = float(r["E_fixed"]), float(r["E_oracle"])
    kept = eo < ef
    W[kept] = bt709_weights(cues)
    eo = np.maximum(eo, ef)
    W = project(W, constraint)
    return {"W": W, "E_fixed": ef, "E_oracle": eo, "kept_bt709": kept,
            "sha": file_sha(csv_path), "file": str(csv_path)}


def default_targets(cues, constraint="simplex"):
    if tuple(cues) == REF_CUES and constraint == "simplex":
        return paths.TARGETS / "t_rgbchroma_dev.csv"
    c = "" if constraint == "simplex" else f"_{constraint}"
    return paths.TARGETS / f"t_{cue_tag(cues)}{c}_dev.csv"


def project(W, constraint="simplex"):
    """Rows onto the weight set of a constraint: simplex / stretch (non-negative, sum 1 --
    the scale is irrelevant after stretching) / affine and affine_stretch (sum 1, negative
    allowed; affine clips the fused grey to [0,1], affine_stretch min-max stretches it)."""
    W = np.atleast_2d(np.asarray(W, float)).copy()
    if constraint in AFFINE:
        return W + (1.0 - W.sum(1, keepdims=True)) / W.shape[1]
    W = np.clip(W, 0, None)
    s = W.sum(1, keepdims=True)
    s[s < 1e-12] = 1.0
    return W / s


# ============================================================================ splits
def dev_split(sources, seed, val_frac=0.25):
    """Per-seed train/held-out split, stratified by source (25 % of each source held out)."""
    rng = np.random.default_rng(1000 + int(seed))
    tr, te = [], []
    for s in sorted(set(sources)):
        idx = np.where(np.asarray(sources) == s)[0]
        idx = idx[rng.permutation(len(idx))]
        nv = max(1, int(round(len(idx) * val_frac)))
        te.extend(idx[:nv].tolist())
        tr.extend(idx[nv:].tolist())
    return np.array(sorted(tr)), np.array(sorted(te))


def make_split(kind, sources, seed):
    """'dev' (75/25 per seed), 'all' (train on everything; no held-out), 'loso:<SRC>'."""
    n = len(sources)
    if kind == "dev":
        return dev_split(sources, seed)
    if kind == "all":
        return np.arange(n), np.array([], int)
    if kind.startswith("loso:"):
        held = kind.split(":", 1)[1]
        s = np.asarray(sources)
        if held not in set(s):
            raise ValueError(f"no images from source {held}")
        return np.where(s != held)[0], np.where(s == held)[0]
    raise ValueError(kind)


# ============================================================================ parallel
def _paths_state():
    """The folder settings of this process (paths.ROOT and everything derived from it)."""
    return {k: v for k, v in vars(paths).items() if k.isupper() and isinstance(v, Path)}


def _init_worker(state):
    """Runs first in every worker: same folders as the parent, even when the parent moved them
    (the self-test does). Under Windows 'spawn' a worker re-imports paths.py from scratch."""
    for k, v in state.items():
        setattr(paths, k, v)


def pmap(fn, jobs, workers, desc="", chunksize=1):
    """map() over processes (workers > 1) or in-process, with progress lines."""
    jobs = list(jobs)
    t0 = time.perf_counter()
    step = max(1, len(jobs) // 10)
    if workers > 1 and len(jobs) > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(workers, initializer=_init_worker, initargs=(_paths_state(),)) as ex:
            for k, r in enumerate(ex.map(fn, jobs, chunksize=chunksize)):
                if desc and (k + 1) % step == 0:
                    print(f"  [{desc}] {k + 1}/{len(jobs)}  ({time.perf_counter() - t0:.0f} s)")
                yield r
    else:
        for k, j in enumerate(jobs):
            r = fn(j)
            if desc and (k + 1) % step == 0:
                print(f"  [{desc}] {k + 1}/{len(jobs)}  ({time.perf_counter() - t0:.0f} s)")
            yield r


FKEYS = ("E", "CCPR", "CCFR", "CCPR_iso", "OOR")


def _score_protos_job(args):
    img_file, idx, cues, protos, full_set, mode, screen = args
    imgs = np.load(img_file, mmap_mode="r")
    K = len(protos)
    out = []
    for i in idx:
        want_full = i in full_set
        sc = ImageScorer(imgs[i], cues, quick=True, full=want_full, iso=want_full, mode=mode, screen=screen)
        q = np.array([sc.quick(w) for w in protos])
        if want_full:
            f = [sc.full(w) for w in protos]
            F = np.array([[d[k] for k in FKEYS] for d in f])
        else:
            F = np.full((K, len(FKEYS)), np.nan)
        out.append((i, q, F))
    return out


def score_protos(pool, cues, protos, idx_quick, idx_full, workers=1, desc="score",
                 mode="clip", screen="q5_2500"):
    """Quick E of every prototype on idx_quick; full E, CCPR, CCFR, CCPR-iso on idx_full.

    Returns dict of (N, K) arrays (NaN where not computed)."""
    N, K = len(pool), len(protos)
    Q = np.full((N, K), np.nan)
    F = np.full((N, K, len(FKEYS)), np.nan)
    idx = sorted(set(map(int, idx_quick)) | set(map(int, idx_full)))
    fs = frozenset(map(int, idx_full))
    chunks = [idx[a:a + 8] for a in range(0, len(idx), 8)]
    jobs = [(str(pool.img_file), c, cues, np.asarray(protos, float), fs, mode, screen) for c in chunks]
    for res in pmap(_score_protos_job, jobs, workers, desc):
        for i, q, f in res:
            Q[i], F[i] = q, f
    out = {"E_quick": Q}
    out.update({k: F[..., j] for j, k in enumerate(FKEYS)})
    return out


def _score_weights_job(args):
    img_file, items, cues, precision, mode = args
    imgs = np.load(img_file, mmap_mode="r")
    out = []
    for i, w in items:
        sc = ImageScorer(imgs[i], cues, quick=False, full=True, iso=True, precision=precision, mode=mode)
        d = sc.full(w)
        out.append((i,) + tuple(d[k] for k in FKEYS))
    return out


def score_weights(pool, cues, idx, W, workers=1, precision="float64", desc="score", mode="clip"):
    """Full metrics of one weighting per image (regression, blends, float32 check)."""
    items = list(zip(map(int, idx), np.asarray(W, float)))
    chunks = [items[a:a + 8] for a in range(0, len(items), 8)]
    jobs = [(str(pool.img_file), c, cues, precision, mode) for c in chunks]
    res = {}
    for part in pmap(_score_weights_job, jobs, workers, desc):
        for r in part:
            res[r[0]] = r[1:]
    M = np.array([res[int(i)] for i in idx]) if len(idx) else np.zeros((0, len(FKEYS)))
    return {k: M[:, j] for j, k in enumerate(FKEYS)}


# ============================================================================ io
def file_sha(path, n=12):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:n]


def config_key(d, n=10):
    return hashlib.sha1(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:n]


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=1, default=_jsonable), encoding="utf-8")


def _jsonable(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def write_rows(path, rows, fields=None):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fields = fields or list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
