"""device_check.py -- does this device give the PC's output?

The laptop and the Pi have other processors, and the Pi other NumPy and OpenCV builds, so "the same code"
is not yet "the same picture". On 32 pictures (the 8 benchmark images and the 24 Kodak images, native size)
and for both frozen files this script compares, on the device:

    1. fast path against the original code: same prototype, grey within 1e-9 (the rule of equivalence.py);
    2. this device against the PC: the same prototype, and the grey values at 4,096 fixed pixels.

    python src/device_check.py --write      # on the PC, once: makes results/DEVICES/reference_pc.npz
    python src/device_check.py              # on the laptop / Pi (1-2 minutes)
Writes results/DEVICES/check_<device>.csv. Exit code 1 if a rule fails.
"""
import argparse
import hashlib
import sys

import device
_INFO = device.detect()
device.apply(device.plan(_INFO, mode="benchmark", threads=1))

import csv                                        # noqa: E402
import glob                                       # noqa: E402
import os                                         # noqa: E402
import platform                                   # noqa: E402

import numpy as np                                # noqa: E402
from PIL import Image                             # noqa: E402

import paths                                      # noqa: E402
import pipeline                                   # noqa: E402

TOL = 1e-9
REF = paths.RESULTS / "DEVICES" / "reference_pc.npz"
FILES = ("final_np.npz", "lite_np.npz")


def pictures():
    a = sorted(glob.glob(str(paths.ROOT / "data" / "Color250_rgb" / "*.png")))[:8]      # bench_pipeline.py's rule
    return a + sorted(glob.glob(str(paths.ROOT / "data" / "Kodak" / "*.png")))


def sample(g):
    return g.ravel()[np.random.default_rng(0).integers(0, g.size, 4096)]


def sha(f):
    return hashlib.sha256(open(f, "rb").read()).hexdigest()[:12]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="on the PC: store this machine's outputs as the reference")
    ap.add_argument("--label", default=None)
    a = ap.parse_args()
    label, fs = a.label or _INFO.label(), pictures()
    if not fs:
        raise SystemExit("no pictures in data/Color250_rgb and data/Kodak")
    ref = None if a.write else (np.load(REF) if REF.exists() else None)
    rows, picks, greys = [], [], []
    for name in FILES:
        slow = pipeline.Decolorizer.load(str(paths.FROZEN / name))
        fast = pipeline.Decolorizer.load(str(paths.FROZEN / name), fast=True)
        for f in fs:
            with Image.open(f) as im:
                img = np.ascontiguousarray(np.asarray(im.convert("RGB"), np.uint8))
            g0 = slow(img)
            j0 = slow.last_prototype
            g1 = fast(img)
            j1 = fast.last_prototype
            picks.append(j1)
            greys.append(sample(g1))
            r = {"device": label, "file": name, "image": os.path.basename(f), "prototype": j1, "fast_same_pick": int(j0 == j1),
                 "fast_max_difference": float(np.abs(g0 - g1).max()), "pc_same_pick": "", "pc_max_difference": ""}
            if ref is not None:
                k = len(picks) - 1
                if str(ref["names"][k]) != r["image"]:
                    raise SystemExit("the pictures differ from the reference's")
                r["pc_same_pick"] = int(ref["picks"][k] == j1)
                r["pc_max_difference"] = float(np.abs(ref["greys"][k] - greys[-1]).max())
            rows.append(r)
    ok = all(r["fast_same_pick"] and r["fast_max_difference"] <= TOL for r in rows)
    print(f"{label}: {_INFO.model}, {platform.machine()}, Python {platform.python_version()}, NumPy {np.__version__}, OpenCV {__import__('cv2').__version__}")
    print("frozen files: " + ", ".join(f"{n} {sha(paths.FROZEN / n)}" for n in FILES))
    print(f"fast path against the original code: {sum(1 - r['fast_same_pick'] for r in rows)} different picks of {len(rows)}, "
          f"largest grey difference {max(r['fast_max_difference'] for r in rows):.1e}  ->  {'PASSED' if ok else 'FAILED'}")
    if a.write:
        paths.ensure(REF.parent)
        np.savez_compressed(REF, names=np.array([r["image"] for r in rows]), picks=np.array(picks), greys=np.array(greys))
        print(f"reference written: {paths.rel(REF)}")
    elif ref is None:
        print("no reference from the PC in results/DEVICES: only the first check was made")
    else:
        bad = [r for r in rows if not r["pc_same_pick"]]
        same = [r["pc_max_difference"] for r in rows if r["pc_same_pick"]]
        ok = ok and not bad and max(same) <= TOL
        print(f"this device against the PC: {len(bad)} different picks of {len(rows)}, largest grey difference where the pick is the same "
              f"{max(same) if same else float('nan'):.1e}  ->  {'SAME OUTPUT AS THE PC' if not bad and max(same) <= TOL else 'DIFFERS'}")
        for r in bad:
            print(f"   {r['file']} {r['image']}: prototype {r['prototype']} here")
    out = paths.results_dir("DEVICES") / f"check_{label}.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {paths.rel(out)}")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
