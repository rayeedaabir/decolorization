#!/usr/bin/env python3
"""Oracle: the best per-image weighting over the cue bank .

Random (Dirichlet) search over the cue simplex maximising the E-score, then local
hill-climbing; compared against the fixed BT.709 weighting. Writes per-image best weights
-- the training targets for the codebook and the selector.

How it works:
  * ContrastScorer (fast_metrics.py): the image's Lab conversion and pixel pairs are
    computed once instead of ~200 times (fast_metrics.py gives identical E-scores);
  * only the cues the search can use are computed (MSR is skipped for --cues R,G,B,CHROMA);
  * by default one shared random generator, images in file order. --per-image-seed gives each image its own seeded
    generator, so the result no longer depends on file order and the work can be spread
    over CPU cores (--workers, default: chosen by device.py for this machine);
  * --list reads image paths from a file (splits/dev_pool.txt) and --exclude drops every
    test-benchmark image listed in splits/exclude_test_benchmarks.txt.

    # the targets of the development pool, all spare cores
    python src/cue_search.py --list splits/dev_pool.txt --cues R,G,B,CHROMA --per-image-seed \
        --exclude splits/exclude_test_benchmarks.txt --out artifacts/targets/t_rgbchroma_dev.csv

"""
import sys


def _pre(flag, default=None):
    for i, t in enumerate(sys.argv):
        if t == flag and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if t.startswith(flag + "="):
            return t.split("=", 1)[1]
    return default


import device                                           # noqa: E402  stdlib + psutil only
_W = _pre("--workers", "auto")
_PLAN = device.plan(mode="batch", workers=None if _W in (None, "auto") else int(_W))
device.apply(_PLAN)                                     # 1 thread per worker, before numpy

import argparse                                         # noqa: E402
import csv                                              # noqa: E402
import hashlib                                          # noqa: E402
import os                                               # noqa: E402
import time                                             # noqa: E402

import numpy as np                                      # noqa: E402
from PIL import Image                                   # noqa: E402

import pipeline                                         # noqa: E402
from cues import BT709, N_CUES, CUE_NAMES, collect      # noqa: E402
from fast_metrics import ContrastScorer                 # noqa: E402

SEARCH_TAUS = range(5, 41, 5)             # coarse sweep during search (speed)


def load(p, size=256):
    """Image as float64 [0,1] at size x size (PIL default resample) -- as the original."""
    return np.asarray(Image.open(p).convert("RGB").resize((size, size)), np.float64) / 255


def parse_cues(spec):
    """'all' | comma list of indices ('0,1,2') | comma list of names ('R,G,B,CHROMA')."""
    if spec is None or spec.strip().lower() in ("all", ""):
        return list(range(N_CUES))
    out = []
    for tok in spec.split(","):
        tok = tok.strip()
        if not tok:
            continue
        if tok.isdigit():
            out.append(int(tok))
        else:
            up = tok.upper()
            if up not in CUE_NAMES:
                raise SystemExit(f"unknown cue '{tok}'. Use indices 0..{N_CUES-1} or names {CUE_NAMES}")
            out.append(CUE_NAMES.index(up))
    out = sorted(set(out))
    if not out or any(i < 0 or i >= N_CUES for i in out):
        raise SystemExit(f"--cues must select from 0..{N_CUES-1} ({CUE_NAMES})")
    return out


def search(rgb, n_samples, rng, active=None, hill_steps=50, hill_sigma=0.07, exact=True):
    """Identical logic and random-number order to the original cue_search.search()."""
    if active is None:
        active = list(range(N_CUES))
    active = np.asarray(active, int)
    stack = pipeline.cue_stack(rgb, tuple(int(c) for c in active), exact=exact)   # active cues only
    sq = ContrastScorer(rgb, taus=SEARCH_TAUS, n_pairs=2500)
    sf = ContrastScorer(rgb)
    quick = lambda w: sq.E(pipeline.fuse(stack, w[active]))
    full = lambda w: sf.E(pipeline.fuse(stack, w[active]))

    def sample():
        w = np.zeros(N_CUES)
        w[active] = rng.dirichlet(np.ones(len(active)))
        return w

    # E_fixed is always the TRUE BT.709 reference (R,G,B only), whatever the active subset
    bt = pipeline.fuse(pipeline.cue_stack(rgb, (0, 1, 2)), BT709[:3]) \
        if not all(c in active for c in (0, 1, 2)) else None
    e_fixed = sf.E(bt) if bt is not None else full(BT709)
    w0 = np.zeros(N_CUES); w0[active] = BT709[active]
    s = w0.sum()
    best_w = (w0 / s) if s > 1e-9 else sample()
    best_q = quick(best_w)
    for _ in range(n_samples):
        w = sample()
        q = quick(w)
        if q > best_q:
            best_q, best_w = q, w
    best_e = full(best_w)
    for _ in range(hill_steps):
        cand = best_w.copy()
        cand[active] = np.abs(best_w[active] + rng.normal(0, hill_sigma, len(active)))
        ssum = cand[active].sum()
        if ssum > 1e-9:
            cand[active] /= ssum
        e = full(cand)
        if e > best_e:
            best_e, best_w = e, cand
    return e_fixed, best_e, best_w


def image_seed(base_seed, path):
    h = hashlib.sha256(f"{base_seed}|{os.path.basename(path)}".encode()).digest()
    return int.from_bytes(h[:8], "little")


def _work(job):
    path, n_samples, active, base_seed, size = job
    rng = np.random.default_rng(image_seed(base_seed, path))
    e_fix, e_best, w = search(load(path, size), n_samples, rng, active, exact=False)
    return path, e_fix, e_best, w


def read_list(path):
    with open(path, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--images", help="image folder")
    src.add_argument("--list", help="text file, one image path per line (e.g. splits/dev_pool.txt)")
    ap.add_argument("--per-class", type=int, default=0)
    ap.add_argument("--recursive", action="store_true")
    ap.add_argument("--samples", type=int, default=150)
    ap.add_argument("--size", type=int, default=256)
    ap.add_argument("--cues", default="all")
    ap.add_argument("--exclude", default=None, help="test-benchmark manifest to skip")
    ap.add_argument("--per-image-seed", action="store_true",
                    help="seed each image separately (order-independent, parallel)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", default="auto", help="'auto' (device.py) or a number; needs --per-image-seed")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    workers = _PLAN.workers if a.per_image_seed else 1
    if not a.per_image_seed and a.workers not in ("auto", "1"):
        raise SystemExit("--workers needs --per-image-seed (exact mode is sequential by design)")

    active = parse_cues(a.cues)
    files = read_list(a.list) if a.list else collect(a.images, a.recursive or bool(a.per_class), a.per_class)
    if a.exclude:
        from build_splits import load_exclusion, is_excluded
        excl = load_exclusion(a.exclude)
        before = len(files)
        files = [f for f in files if not is_excluded(f, excl)]
        print(f"exclusion manifest: dropped {before - len(files)} test-benchmark image(s)")
    if not files:
        raise SystemExit("no images to search")
    print(device.summary(device.detect(), _PLAN))
    print(f"{len(files)} images  cues={[CUE_NAMES[i] for i in active]}  "
          f"mode={'per-image-seed' if a.per_image_seed else 'exact (original-identical)'}  "
          f"workers={workers}")

    t0 = time.perf_counter()
    results = []
    if a.per_image_seed:
        jobs = [(f, a.samples, active, a.seed, a.size) for f in files]
        if workers > 1:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(workers) as ex:
                for k, r in enumerate(ex.map(_work, jobs, chunksize=4)):
                    results.append(r)
                    if (k + 1) % 50 == 0:
                        print(f"  {k+1}/{len(files)}  ({time.perf_counter()-t0:.0f}s)")
        else:
            for k, j in enumerate(jobs):
                results.append(_work(j))
                if (k + 1) % 50 == 0:
                    print(f"  {k+1}/{len(files)}  ({time.perf_counter()-t0:.0f}s)")
    else:
        rng = np.random.default_rng(0)                 # exactly as the original
        for k, f in enumerate(files):
            e_fix, e_best, w = search(load(f, a.size), a.samples, rng, active, exact=True)
            results.append((f, e_fix, e_best, w))
            if (k + 1) % 25 == 0:
                print(f"  {k+1}/{len(files)}  ({time.perf_counter()-t0:.0f}s)")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", newline="") as fh:
        w_ = csv.writer(fh)
        w_.writerow(["path", "image", "w_R", "w_G", "w_B", "w_MSR", "w_CHROMA", "E_fixed", "E_oracle"])
        for f, e_fix, e_best, w in results:
            w_.writerow([f, os.path.basename(f)] + [round(v, 5) for v in w] +
                        [round(e_fix, 4), round(e_best, 4)])
    fx = np.array([r[1] for r in results]); ox = np.array([r[2] for r in results])
    el = time.perf_counter() - t0
    print(f"images={len(results)}  {el:.0f}s total  ({el/len(results):.2f}s/image)")
    print(f"  E  fixed BT.709 weighting : {fx.mean():.4f}")
    print(f"  E  per-image oracle       : {ox.mean():.4f}")
    print(f"  mean improvement          : {(ox-fx).mean():+.4f}  ({(ox-fx).mean()/fx.mean()*100:+.2f}%)")
    print(f"  wrote targets -> {a.out}")


if __name__ == "__main__":
    main()
