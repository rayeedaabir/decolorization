#!/usr/bin/env python3
"""Build the data splits: test images to exclude, development pool, recognition splits.

Three outputs, all in splits/:

1. exclude_test_benchmarks.txt
   Every test image (Color250, Cadik, CSDD), identified by a hash of its DECODED
   PIXELS (so a renamed copy or a .ppm->.png conversion is still caught), plus its path.
   Nothing in this manifest may ever be used for codebook construction, selector
   training, ablations or tuning.

2. dev_pool.txt
   The development pool: class-balanced samples of UC Merced and AID plus the
   DIV2K training photos. Any image whose pixels match the exclusion manifest is dropped
   (and reported). Every script that trains or tunes reads this list.

3. downstream_<name>_s<seed>.json   (UC Merced, AID)
   Train / val / test file lists per seed, stratified by class (default 70/15/15).
   Images that are in the dev pool are forced into TRAIN, so the downstream test split
   never contains an image the decolorizer was trained on.

    python src/build_splits.py \
        --test Color250=data/Color250_rgb Cadik=data/Cadik_rgb CSDD=data/CSDD \
        --dev-ucm data/UCM/images --dev-ucm-per-class 20 \
        --dev-aid data/AID/data   --dev-aid-per-class 15 \
        --dev-div2k data/DIV2K/DIV2K_train_HR \
        --downstream UCM=data/UCM/images AID=data/AID/data --seeds 0 1 2 3 4

Re-running with the same arguments gives the same files (everything is seeded).
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

EXTS = (".png", ".jpg", ".jpeg", ".bmp", ".ppm", ".tif", ".tiff")


def pixel_hash(path):
    """SHA-1 of the decoded RGB pixels (+ shape). Format/name independent."""
    a = np.asarray(Image.open(path).convert("RGB"), np.uint8)
    h = hashlib.sha1(np.array(a.shape, np.int64).tobytes())
    h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def list_images(root, recursive=True):
    root = Path(root)
    it = root.rglob("*") if recursive else root.glob("*")
    return sorted(str(p) for p in it if p.suffix.lower() in EXTS and p.is_file())


def per_class_sample(root, k, seed):
    """k images per class subfolder, seeded (same rule as cues.collect(per_class=k))."""
    rng = np.random.default_rng(seed)
    out = []
    for sub in sorted(p for p in Path(root).iterdir() if p.is_dir()):
        fs = sorted(str(f) for f in sub.iterdir() if f.suffix.lower() in EXTS)
        if fs:
            out += [fs[i] for i in sorted(rng.permutation(len(fs))[:k])]
    return out


# --------------------------------------------------------------------- exclusion manifest
def load_exclusion(path):
    """-> dict with 'hashes' (set) and 'names' (set of basenames, informational)."""
    hashes, names = set(), set()
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith("#") or not ln.strip():
                continue
            h, _, p = ln.rstrip("\n").partition("\t")
            hashes.add(h)
            names.add(os.path.basename(p))
    return {"hashes": hashes, "names": names}


def is_excluded(path, excl):
    try:
        return pixel_hash(path) in excl["hashes"]
    except Exception:
        return False


def write_exclusion(test_sets, out):
    n = 0
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("# Test benchmarks -- NEVER use for training, tuning or ablations\n")
        fh.write("# sha1(decoded RGB pixels)<TAB>path\n")
        for name, root in test_sets:
            files = list_images(root)
            if not files:
                print(f"  [warn] no images under {root} ({name})")
            for f in files:
                fh.write(f"{pixel_hash(f)}\t{f}\n")
                n += 1
            print(f"  {name:10s} {len(files):5d} images  ({root})")
    return n


# --------------------------------------------------------------------- downstream splits
def downstream_split(root, dev_set, seed, val=0.15, test=0.15):
    """Stratified train/val/test; dev-pool images always go to train."""
    rng = np.random.default_rng(seed)
    split = {"train": [], "val": [], "test": []}
    classes = sorted(p.name for p in Path(root).iterdir() if p.is_dir())
    for c in classes:
        fs = sorted(str(f) for f in (Path(root) / c).iterdir() if f.suffix.lower() in EXTS)
        n = len(fs)
        n_test, n_val = int(round(n * test)), int(round(n * val))
        free = [f for f in fs if os.path.normpath(f) not in dev_set]
        forced = [f for f in fs if os.path.normpath(f) in dev_set]
        if len(free) < n_test + n_val:
            raise SystemExit(f"class {c}: only {len(free)} non-dev images for "
                             f"{n_test}+{n_val} test/val -- lower the dev per-class count")
        perm = [free[i] for i in rng.permutation(len(free))]
        split["test"] += [(f, c) for f in perm[:n_test]]
        split["val"] += [(f, c) for f in perm[n_test:n_test + n_val]]
        split["train"] += [(f, c) for f in perm[n_test + n_val:]] + [(f, c) for f in forced]
    split["classes"] = classes
    split["seed"] = seed
    return split


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", nargs="+", default=[], metavar="NAME=DIR")
    ap.add_argument("--dev-ucm"); ap.add_argument("--dev-ucm-per-class", type=int, default=20)
    ap.add_argument("--dev-aid"); ap.add_argument("--dev-aid-per-class", type=int, default=15)
    ap.add_argument("--dev-div2k"); ap.add_argument("--dev-div2k-max", type=int, default=0,
                                                    help="0 = all DIV2K training images")
    ap.add_argument("--dev-seed", type=int, default=0)
    ap.add_argument("--downstream", nargs="*", default=[], metavar="NAME=DIR")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--val", type=float, default=0.15); ap.add_argument("--test-frac", type=float, default=0.15)
    ap.add_argument("--outdir", default=None)
    a = ap.parse_args()

    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    if a.outdir:
        outdir = Path(a.outdir)
    else:
        try:
            import paths
            outdir = Path(paths.SPLITS)
        except Exception:
            outdir = here / "splits"
    outdir.mkdir(parents=True, exist_ok=True)

    # 1. exclusion manifest
    excl_path = outdir / "exclude_test_benchmarks.txt"
    if a.test:
        print("Test benchmarks:")
        tests = [tuple(t.split("=", 1)) for t in a.test]
        n = write_exclusion(tests, excl_path)
        print(f"  -> {excl_path}  ({n} images)")
    if not excl_path.exists():
        raise SystemExit("no exclusion manifest yet -- pass --test NAME=DIR at least once")
    excl = load_exclusion(excl_path)

    # 2. dev pool
    dev = []
    if a.dev_ucm:
        dev += [("UCM", f) for f in per_class_sample(a.dev_ucm, a.dev_ucm_per_class, a.dev_seed)]
    if a.dev_aid:
        dev += [("AID", f) for f in per_class_sample(a.dev_aid, a.dev_aid_per_class, a.dev_seed)]
    if a.dev_div2k:
        fs = list_images(a.dev_div2k, recursive=False)
        if a.dev_div2k_max:
            rng = np.random.default_rng(a.dev_seed)
            fs = [fs[i] for i in sorted(rng.permutation(len(fs))[:a.dev_div2k_max])]
        dev += [("DIV2K", f) for f in fs]
    if dev:
        kept, dropped = [], []
        for src, f in dev:
            (dropped if pixel_hash(f) in excl["hashes"] else kept).append((src, f))
        with open(outdir / "dev_pool.txt", "w", encoding="utf-8") as fh:
            fh.write("# Development pool (one image path per line)\n")
            for _, f in kept:
                fh.write(f + "\n")
        counts = {}
        for src, _ in kept:
            counts[src] = counts.get(src, 0) + 1
        print(f"Development pool: {len(kept)} images {counts}"
              f"{'' if not dropped else f'  -- dropped {len(dropped)} matching test images'}")
        for _, f in dropped:
            print(f"   dropped (matches a test image): {f}")
        print(f"  -> {outdir / 'dev_pool.txt'}")

    # 3. downstream splits
    dev_set = set()
    if (outdir / "dev_pool.txt").exists():
        with open(outdir / "dev_pool.txt", encoding="utf-8") as fh:
            dev_set = {os.path.normpath(ln.strip()) for ln in fh if ln.strip() and not ln.startswith("#")}
    for spec in a.downstream:
        name, root = spec.split("=", 1)
        for s in a.seeds:
            sp = downstream_split(root, dev_set, s, a.val, a.test_frac)
            out = outdir / f"downstream_{name}_s{s}.json"
            with open(out, "w", encoding="utf-8") as fh:
                json.dump(sp, fh, indent=0)
            print(f"Recognition split {name}, seed {s}: train {len(sp['train'])}  val {len(sp['val'])}  "
                  f"test {len(sp['test'])}  -> {out.name}")


if __name__ == "__main__":
    main()
