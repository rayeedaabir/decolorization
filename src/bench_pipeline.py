#!/usr/bin/env python3
"""Latency benchmark for the decolorization pipeline -- one protocol for PC, laptop and Pi.

Benchmark conditions are FIXED on purpose (mode "benchmark" in device.py): one thread, or
the library defaults for the all-threads rows. The device is detected only to label the
results -- never to change how they are measured.

Methods
  bt709, bt709stretch, cv2decolor   baselines (decolorizers.py)
  lu_rt, lu_rt_brief                Lu et al.'s real-time method, both forms (lu_rt.py)
  ours        shared pipeline, the frozen file  (needs --model MODEL.npz)        [deployed path]
  ours_lite   the frozen method without the chroma cue (needs --model-lite LITE.npz)
  ours_fast, ours_lite_fast   the same two with fastpath.py: identical outputs (equivalence.py), less
              arithmetic
  lu_rt_brief_fast            Lu RT (brief form) through the same fastpath.py code, so that the comparison of
              methods is not a comparison of implementations
  gpep_copd, dcn_a            other authors' official code (external_methods.py), on the CPU
  ours_torch  shared pipeline, PyTorch selector (needs --ckpt and --codebook)
  ours_f32    as 'ours' with the float32 cue bank (ablation D21)
  ours_ref    learned selector with a PIL thumbnail and all cues stacked (needs --ckpt and --codebook)

    python src/bench_pipeline.py --threads 1 --images data/Color250_rgb --model MODEL.npz \
        --ckpt MODEL.pt --codebook CODEBOOK.npz --methods bt709,bt709stretch,cv2decolor,ours,ours_torch,ours_f32,ours_ref
    python src/bench_pipeline.py --threads 0 ...same...           # all-threads rows

Output: results/timing/bench_<label>_<threads>t_<date>.csv + .system.json beside it.
Before a run whose numbers are reported: plugged in, other programs closed, same Windows power
plan on every machine, one minute idle first.
"""
import sys


def _pre(flag, default):
    for i, t in enumerate(sys.argv):
        if t == flag and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if t.startswith(flag + "="):
            return t.split("=", 1)[1]
    return default


import device                                     # noqa: E402  (stdlib + psutil only)
_INFO = device.detect()
_PLAN = device.plan(_INFO, mode="benchmark", threads=int(_pre("--threads", "1")))
device.apply(_PLAN)                               # pins numpy/OpenCV/torch BEFORE they load

import argparse                                   # noqa: E402
import csv                                        # noqa: E402
import glob                                       # noqa: E402
import os                                         # noqa: E402

import numpy as np                                # noqa: E402
from PIL import Image                             # noqa: E402

import threads                                    # noqa: E402
threads.apply_runtime(_PLAN.threads_per_worker)
import paths                                      # noqa: E402
import pipeline                                   # noqa: E402
import timing                                     # noqa: E402


# ----------------------------------------------------------------------------- frames
def load_frames(images, size, n=8, seed=0):
    """uint8 HxWx3 RGB frames as a camera delivers them. The first n images of the folder
    (sorted by name) so every device times the same frames; seeded random otherwise."""
    if images:
        exts = ("*.png", "*.jpg", "*.jpeg", "*.bmp", "*.ppm", "*.tif")
        fs = sorted(f for e in exts for f in glob.glob(os.path.join(images, e)))[:n]
        if not fs:
            raise SystemExit(f"no images under {images}")
        return [np.ascontiguousarray(
            np.asarray(Image.open(f).convert("RGB").resize((size, size), Image.BILINEAR), np.uint8))
            for f in fs]
    rng = np.random.default_rng(seed)
    return [rng.integers(0, 256, (size, size, 3), dtype=np.uint8) for _ in range(n)]


# ----------------------------------------------------------------------------- reference path
class OursRef:
    """An unoptimised implementation, for comparison: PIL bicubic thumbnail,
    cues.opponent_chroma (exact np.cov route), stacked 4-cue fuse."""

    def __init__(self, ckpt, codebook):
        import torch
        from fusion_vit import FusionSelector, load_state_dict, IMG
        self.torch, self.img = torch, IMG
        self.protos = np.asarray(np.load(codebook)["protos"], np.float64)
        self.model = FusionSelector(len(self.protos)).eval()
        self.model.load_state_dict(load_state_dict(ckpt, "cpu"))
        self.w4 = self.protos[:, [0, 1, 2, 4]]

    def __call__(self, frame):
        from cues import _to_float, opponent_chroma
        rgb = _to_float(frame)
        small = np.asarray(Image.fromarray((rgb * 255).astype("uint8")).resize((self.img, self.img)),
                           np.float32) / 255
        with self.torch.no_grad():
            j = int(self.model(self.torch.from_numpy(small).permute(2, 0, 1)[None])[0].argmax())
        cu = np.stack([rgb[..., 0], rgb[..., 1], rgb[..., 2], opponent_chroma(rgb)])
        return pipeline.fuse(cu, self.w4[j])


def build(method, a):
    if method == "ours":
        if not a.model:
            raise SystemExit("'ours' needs --model MODEL.npz (numpy export of the selector)")
        return pipeline.Decolorizer.load(a.model)
    if method == "ours_lite":
        if not a.model_lite:
            raise SystemExit("'ours_lite' needs --model-lite LITE.npz (freeze.py --lite)")
        return pipeline.Decolorizer.load(a.model_lite)
    if method in ("ours_fast", "ours_lite_fast"):       # same outputs, fastpath.py
        f = a.model if method == "ours_fast" else a.model_lite
        if not f:
            raise SystemExit(f"'{method}' needs --model / --model-lite")
        d = pipeline.Decolorizer.load(f, fast=True)
        if d.fast is None:
            raise SystemExit(f"the fast path does not apply to {f}")
        return d
    if method == "ours_f32":
        if not a.model:
            raise SystemExit("'ours_f32' needs --model MODEL.npz")
        return pipeline.Decolorizer.load(a.model, precision="float32")
    if method == "ours_torch":
        if not (a.ckpt and a.codebook):
            raise SystemExit("'ours_torch' needs --ckpt and --codebook")
        return pipeline.Decolorizer.load(f"{a.ckpt},{a.codebook}")
    if method == "ours_ref":
        if not (a.ckpt and a.codebook):
            raise SystemExit("'ours_ref' needs --ckpt and --codebook")
        return OursRef(a.ckpt, a.codebook)
    from decolorizers import get_any
    return get_any(method, **({"device": "cpu"} if method.startswith("dcn_") else {}))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--label", default=None, help="device tag (default: detected, e.g. pc/laptop/pi5)")
    ap.add_argument("--threads", type=int, default=1, help="1 = single thread; 0 = library defaults")
    ap.add_argument("--methods", default="bt709,bt709stretch,cv2decolor,ours")
    ap.add_argument("--sizes", type=int, nargs="+", default=[160, 224, 256])
    ap.add_argument("--images", default=None, help="folder of real images (first 8 by name)")
    ap.add_argument("--warmup", type=int, default=20)
    ap.add_argument("--n", type=int, default=200, help="timed calls per method and size")
    ap.add_argument("--model", default=None, help="frozen .npz (models/final_np.npz)")
    ap.add_argument("--np-weights", dest="model", help=argparse.SUPPRESS)   # v1 name
    ap.add_argument("--model-lite", dest="model_lite", default=None, help="frozen RGB-only variant .npz (freeze.py --lite)")
    ap.add_argument("--ckpt", default=None, help="PyTorch selector .pt")
    ap.add_argument("--codebook", default=None, help="codebook .npz for --ckpt")
    ap.add_argument("--no-stages", action="store_true")
    ap.add_argument("--affinity", type=int, default=-1, help="pin the process to one logical core")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    label = a.label or _INFO.label()
    aff = threads.pin_affinity(a.affinity)
    methods = [m.strip() for m in a.methods.split(",") if m.strip()]
    out = a.out or str(paths.results_dir("timing") / paths.stamped(f"bench_{label}_{a.threads}t.csv").name)
    info = timing.system_info()
    info.update(label=label, device=vars(_INFO), sizes=a.sizes, n=a.n, warmup=a.warmup,
                affinity=aff, images=a.images or "synthetic uint8")

    impl = {}
    for m in methods:
        try:
            impl[m] = build(m, a)
        except SystemExit:
            raise
        except Exception as e:
            print(f"  [skip {m}: {type(e).__name__}: {e}]")

    print(device.summary(_INFO, _PLAN))
    th = info.get("threads", {})
    print(f"label={label}  n={a.n} (+{a.warmup} warm-up)  frames={info['images']}  "
          f"pools: cv2={th.get('cv2_threads')} torch={th.get('torch_threads')} "
          f"OPENBLAS={os.environ.get('OPENBLAS_NUM_THREADS')}")
    for m, f in impl.items():
        if isinstance(f, pipeline.Decolorizer):
            print(f"  {m}: {f.describe()}")
            info[f"{m}_config"] = f.describe()

    rows = []
    hdr = f"{'method':12s}{'size':>6s}{'stage':>11s}{'median':>9s}{'p95':>9s}{'mean':>9s}{'sd':>8s}{'fps':>8s}  flag"
    print("\n" + hdr + "\n" + "-" * len(hdr))
    for size in a.sizes:
        frames = load_frames(a.images, size)
        for m, f in impl.items():
            s = timing.summarize(timing.time_calls(f, frames, a.warmup, a.n))
            rows.append(dict(label=label, method=m, size=size, threads=a.threads, stage="total", **s))
            print(f"{m:12s}{size:>6d}{'total':>11s}{s['median_ms']:9.2f}{s['p95_ms']:9.2f}"
                  f"{s['mean_ms']:9.2f}{s['sd_ms']:8.2f}{s['fps_at_median']:8.1f}"
                  f"  {'THROTTLE?' if s['throttle_flag'] else ''}")
            if isinstance(f, pipeline.Decolorizer) and not a.no_stages:
                tot = 0.0
                for stage, fn, inputs in f.stage_fns(frames):
                    ss = timing.summarize(timing.time_calls(fn, inputs, max(5, a.warmup // 2), a.n))
                    tot += ss["median_ms"]
                    rows.append(dict(label=label, method=m, size=size, threads=a.threads, stage=stage, **ss))
                    print(f"{'':12s}{'':>6s}{stage:>11s}{ss['median_ms']:9.2f}{ss['p95_ms']:9.2f}"
                          f"{ss['mean_ms']:9.2f}{ss['sd_ms']:8.2f}")
                print(f"{'':12s}{'':>6s}{'sum':>11s}{tot:9.2f}   (sum of stage medians)")

    paths.ensure(os.path.dirname(os.path.abspath(out)))
    cols = ["label", "method", "size", "threads", "stage", "n", "median_ms", "p95_ms", "mean_ms",
            "sd_ms", "min_ms", "max_ms", "fps_at_median", "drift_last_vs_first_quarter", "throttle_flag"]
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"\nwrote {out}\n      {timing.write_sidecar(out, info)}")
    flagged = [f"{r['method']}@{r['size']}/{r['stage']}" for r in rows if r["throttle_flag"]]
    if flagged:
        print(f"NOTE: {len(flagged)} run(s) slowed >10% from start to end ({', '.join(flagged[:5])}"
              f"{' ...' if len(flagged) > 5 else ''}). Isolated flags on sub-millisecond stages are "
              f"usually noise; a flag on a 'total' row means re-run before using it.")


if __name__ == "__main__":
    main()
