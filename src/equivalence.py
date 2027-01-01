"""equivalence.py -- is the fast path the same method?

The rule, fixed before the run: the speed-up is used only if, on EVERY
development and test image,
    the chosen prototype is identical, and
    the grey differs by at most 1e-9 at any pixel (on the scale [0, 1]; one 8-bit step is 3.9e-3).
Checked for all frozen files (five seeds of the method and of the RGB-only variant), on:
    the 1,670 development images at 256 x 256 (what the ablations used) and at native resolution;
    the 299 test images at native resolution and at 256 x 256;
    the frames of the demo clip at 256 px wide.
No metric is computed and nothing is chosen here, so the test images are not scored again.

    python src/equivalence.py                    # everything
    python src/equivalence.py --no-native-dev    # without the native development images (the slow part)
    python src/equivalence.py --lu               # Lu RT (brief) through fastpath.py against lu_rt.py, same rule, on the
                                             # development images at 256 x 256 and every test image -> EQUIV_LU
Writes results/EQUIV/table.csv, table.md, mismatches.csv. Exit code 1 if the rule fails.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import argparse                                   # noqa: E402
import glob                                       # noqa: E402
import os                                         # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402

TOL, LU = 1e-9, "lu_rt_brief"
SETS = {"Color250": "data/Color250_rgb", "Cadik": "data/Cadik_rgb", "Kodak-24": "data/Kodak"}
_D = {}


def files():
    f = sorted(glob.glob(str(paths.FROZEN / "final_s*_np.npz")) + glob.glob(str(paths.FROZEN / "lite_s*_np.npz")))
    return f or [str(p) for p in (paths.FROZEN / "final_np.npz", paths.FROZEN / "lite_np.npz") if p.exists()]


def compare(img, npzs):
    """[(file, same pick, largest grey difference, 8-bit pixels that differ, frame solved by the original chroma code)]"""
    import pipeline
    q = lambda g: np.floor(g * 255.0 + 0.5)
    if npzs == [LU]:                                 # Lu RT's own code against fastpath.LuRTFast, before its 8-bit rounding
        import fastpath
        import lu_rt
        w = lu_rt.GRID[lu_rt.select(img, "brief")]
        f = _D.setdefault(LU, fastpath.LuRTFast())
        a, b = (img[..., 0] * w[0] + img[..., 1] * w[1] + img[..., 2] * w[2]) / 255.0, f(img)
        mx = float(np.abs(a - b).max())
        return [(LU, int(tuple(w) == tuple(f.last) or mx <= TOL), mx, int((q(a) != q(b)).sum()))]   # on a grey picture every weighting ties
    for f in npzs:
        if f not in _D:
            _D[f] = (pipeline.Decolorizer.load(f), pipeline.Decolorizer.load(f, fast=True))
            if _D[f][1].fast is None:
                raise SystemExit(f"the fast path does not apply to {f}")
    out, stack, cm = [], None, None
    img = np.ascontiguousarray(img)
    for f in npzs:
        ref, fst = _D[f]
        F = fst.fast
        if F.has_c:                                  # the chroma cue does not depend on the seed: once per image
            if stack is None:
                stack, cm = ref.cues(img), F.cues(img, pipeline.chroma_cue)
            st, c = stack, cm
        else:
            st, c = ref.cues(img), None
        j = ref.select(img, st)
        k = F.select(img, c)
        a, b = pipeline.fuse(st, ref.w[j]), F.fuse(img, c, k)
        out.append((os.path.basename(f), int(j == k), float(np.abs(a - b).max()), int((q(a) != q(b)).sum())))
    return out


def _file_job(args):
    path, npzs = args
    from PIL import Image
    with Image.open(mc.abspath(path)) as im:
        return compare(np.asarray(im.convert("RGB"), np.uint8), npzs)


def _npy_job(args):
    f, i, npzs = args
    return compare(np.load(f, mmap_mode="r")[i], npzs)


def _resized_job(args):
    return compare(mc.load256(args[0]), args[1])


def clip_frames(clip, width=256):
    import cv2
    cap, out = cv2.VideoCapture(clip), []
    while True:
        ok, f = cap.read()
        if not ok:
            return out
        h = max(8, round(width * f.shape[0] / f.shape[1]))
        out.append(cv2.cvtColor(cv2.resize(f, (width, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-native-dev", action="store_true")
    ap.add_argument("--lu", action="store_true", help="check Lu RT (brief) through fastpath.py instead")
    ap.add_argument("--clip", default="data/clips/demo_clip_640.mp4")
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    npzs = [LU] if a.lu else files()
    if not npzs:
        raise SystemExit("no frozen files -- run freeze.py first")
    pool, W = mc.dev_pool(PLAN.workers), PLAN.workers
    groups = [("Development images, 256 x 256", _npy_job, [(str(pool.img_file), i, npzs) for i in range(len(pool))], pool.paths)]
    if not (a.no_native_dev or a.lu):
        groups.append(("Development images, native resolution", _file_job, [(p, npzs) for p in pool.paths], pool.paths))
    for s, d in SETS.items():
        fs = sorted(glob.glob(str(paths.ROOT / d / "*.png")))
        if fs:
            groups.append((f"{s} (test), native resolution", _file_job, [(f, npzs) for f in fs], fs))
            groups.append((f"{s} (test), 256 x 256", _resized_job, [(f, npzs) for f in fs], fs))
    clip = str(mc.abspath(a.clip))
    if os.path.exists(clip):
        fr = clip_frames(clip)
        groups.append((f"{os.path.basename(clip)}, 256 px wide", None, fr, [f"frame {k}" for k in range(len(fr))]))
    rows, bad = [], []
    for name, job, jobs, ids in groups:
        t0 = time.perf_counter()
        res = list(mc.pmap(job, jobs, W, name, 4)) if job else [compare(f, npzs) for f in jobs]
        flat = [(ids[i],) + r for i, rr in enumerate(res) for r in rr]
        bad += [{"group": name, "image": i, "file": f, "same_pick": s, "max_grey_difference": g, "pixels_8bit": n}
                for i, f, s, g, n in flat if not s or g > TOL]
        rows.append({"images": name, "n_images": len(ids), "frozen_files": len(npzs), "comparisons": len(flat),
                     "different_picks": sum(1 - r[2] for r in flat), "max_grey_difference": max(r[3] for r in flat),
                     "8bit_pixels_that_differ": sum(r[4] for r in flat), "minutes": (time.perf_counter() - t0) / 60})
        print(f"  {name}: {rows[-1]['different_picks']} different picks, largest grey difference {rows[-1]['max_grey_difference']:.1e}", flush=True)
    ok = not bad
    out = paths.results_dir("EQUIV_LU" if a.lu else "EQUIV")
    mc.write_rows(out / "table.csv", rows)
    mc.write_rows(out / "mismatches.csv", bad, ["group", "image", "file", "same_pick", "max_grey_difference", "pixels_8bit"])
    L = ["# EQUIV_LU -- Lu RT (brief text) through fastpath.py against lu_rt.py" if a.lu else
         "# EQUIV -- The fast path against the frozen method's original code", "",
         f"_equivalence.py, {time.strftime('%d %b %Y %H:%M')}. Rule: same prototype on every image and a grey difference of at most "
         f"{TOL:g}. **{'PASSED' if ok else 'FAILED: do not use the fast path'}** "
         f"({sum(r['comparisons'] for r in rows)} comparisons, {len(bad)} outside the rule)._", "",
         "| Images | Images (n) | Frozen files | Comparisons | Different picks | Largest grey difference | 8-bit pixels that differ |",
         "|---|---|---|---|---|---|---|"]
    L += [f"| {r['images']} | {r['n_images']} | {r['frozen_files']} | {r['comparisons']} | {r['different_picks']} | "
          f"{r['max_grey_difference']:.1e} | {r['8bit_pixels_that_differ']} |" for r in rows]
    if a.lu:
        L += ["", "Lu RT's weights are multiples of 0.1, so a grey value often lies exactly between two 8-bit levels; there the last bit "
              "of the arithmetic decides, which is why 8-bit pixels differ by one level although the greys agree to 1e-15."]
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
