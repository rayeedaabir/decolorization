"""The smallest way to use the method: a thin wrapper around pipeline.py, with no PyTorch.

Runs on a PC, a laptop and a Raspberry Pi; needs NumPy and OpenCV only.

    from pi_decolor import Decolorizer
    dec = Decolorizer("final_np.npz")          # once, at startup (frozen by freeze.py)
    gray = dec(frame_rgb)                      # uint8 RGB (preferred) or float [0,1] -> HxW float

    python src/pi_decolor.py --self-test           # sanity check, no camera needed
    python src/pi_decolor.py --bench --size 224    # quick latency (bench_pipeline.py gives the numbers of the article)
"""
import argparse
import time

import numpy as np

import pipeline


class Decolorizer(pipeline.Decolorizer):
    """pipeline.Decolorizer constructed from an .npz path: the frozen energy method
    (final_np.npz / lite_np.npz from freeze.py) or an older numpy ViT export."""

    def __init__(self, npz_path="final_np.npz", **kw):
        super().__init__(pipeline.load_selector(npz_path), **kw)
        sel = self.selector
        if not self.energy:                          # export of a learned selector
            self.dim, self.patch, self.depth, self.heads = sel.dim, sel.patch, sel.depth, sel.heads


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", default="final_np.npz")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--bench", action="store_true")
    ap.add_argument("--size", type=int, default=224)
    ap.add_argument("--reps", type=int, default=20)
    a = ap.parse_args()

    dec = Decolorizer(a.weights)
    print("loaded:", dec.describe())

    if a.self_test:
        rng = np.random.default_rng(0)
        for s in (128, 224, 256):
            img = rng.integers(0, 256, (s, s, 3), dtype=np.uint8)
            g = dec(img)
            assert g.shape == (s, s), g.shape
            assert 0.0 <= g.min() and g.max() <= 1.0
            print(f"  {s}x{s}: ok, prototype {dec.last_prototype}, range [{g.min():.3f}, {g.max():.3f}]")
        print("SELF-TEST PASSED")

    if a.bench:
        rng = np.random.default_rng(1)
        imgs = [rng.integers(0, 256, (a.size, a.size, 3), dtype=np.uint8) for _ in range(4)]
        dec(imgs[0])
        t = time.perf_counter()
        for _ in range(a.reps):
            for im in imgs:
                dec(im)
        dt = (time.perf_counter() - t) / (a.reps * len(imgs))
        print(f"  {a.size}x{a.size}: {dt*1e3:.1f} ms/frame  ({1/dt:.1f} fps)  "
              f"[quick check -- use bench_pipeline.py for reported numbers]")


if __name__ == "__main__":
    main()
