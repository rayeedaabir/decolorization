"""external_methods.py -- other authors' official code as decolorizers.

Two methods of the test-set tables. Their files are used as downloaded; nothing in them is edited.

  gpep_copd      GPEP/COPD, Zhang, Yang & Xu / Chen (Lanzhou University of Technology),
                 Zenodo 10.5281/zenodo.20184382. ONE method: src/main_decolorization.py,
                 function gpep_decolorization_copd(BGR uint8) -> grey uint8.
  dcn_a, dcn_b, dcn_c
                 DeColorful-Net, Shin et al., CVPR 2024: the grey picture in the style of
                 expert A, B or C. The network must be told a style and an object class:
                   style   the three experts are three rows; none is picked on test
                           results;
                   object  (non-human / human / building / nature) is not given for our images, so
                           the authors' own classifier head decides it.
                 The network works at 512 x 512, as in their loader (PIL resize), and its
                 colour coefficients are applied to the full-size image through the authors' own
                 `ori_img` argument, so the output has native resolution.
                 Two things differ from running their test.py, neither changes a weight: the
                 constructor's load of an ImageNet VGG-19 from the author's disk
                 ('/seunghyun/vgg19-dcbb9e9d.pth') is skipped, because the released checkpoint
                 overwrites those weights; and the checkpoint is loaded for the CPU or the GPU.

Where the downloads are looked for: anywhere below external/ in the repository, whatever the
folders are called (the links to both downloads are in data/README.md):
    GPEP/COPD        ... src\\main_decolorization.py
    DeColorful-Net   ... models\\network.py beside dataloader\\, and step1.pth.tar + step2_best.pth.tar

    python src/external_methods.py --check      # one minute, BEFORE a long run: are the downloads complete?
    python src/external_methods.py --export     # every test image -> external_outputs/<method>/<set>/*.png
    python src/external_methods.py --time-gpu   # DeColorful-Net on the GPU, 256/512/1024 px -> timing/
"""
import argparse
import importlib
import importlib.util
import os
import sys
from pathlib import Path

import numpy as np

import paths

LABELS = {"gpep_copd": "GPEP/COPD 2026", "dcn_a": "DeColorful-Net (expert A)",
          "dcn_b": "DeColorful-Net (expert B)", "dcn_c": "DeColorful-Net (expert C)"}
STYLE = {"dcn_a": 0, "dcn_c": 1, "dcn_b": 3}      # order of their loader: Expert_A, Expert_C, Input, Expert_B
OBJECTS = ("nonhuman", "human", "building", "nature")
DIM, N_STYLE, N_OBJ, SIDE = 512, 4, 4, 512        # workspace/Expert/Trial1/args.json; Resize((512, 512))
_NETS = {}


def roots():
    return [paths.ROOT / "external"]


def find(name, beside=None):
    """The first file called `name` anywhere below external\\ (zip files are not opened). beside: a folder that
    must lie next to the file's own folder, so that another project's file of the same name is not taken."""
    for r in roots():
        if r.exists():
            hits = sorted((p for p in r.rglob(name) if p.is_file() and "__MACOSX" not in p.parts
                           and (beside is None or (p.parent.parent / beside).is_dir())), key=lambda p: (len(p.parts), str(p)))
            if hits:
                return hits[0]
    return None


def gpep_file():
    return find("main_decolorization.py")


def dcn_file():
    return find("network.py", beside="dataloader")


def missing(key):
    """What is missing for a method, as a list of sentences ([] = ready)."""
    out = []
    if key == "gpep_copd":
        if gpep_file() is None:
            out.append("src\\main_decolorization.py not found anywhere below external\\ (is the zip unpacked?)")
        return out
    if dcn_file() is None:
        out.append("models\\network.py not found anywhere below external\\ (is the zip unpacked?)")
    for w in ("step1.pth.tar", "step2_best.pth.tar"):
        if find(w) is None:
            out.append(f"{w} not found anywhere below external\\ (the README's Google Drive folder, 'Pretrained Model')")
    return out


def available():
    return [k for k in LABELS if not missing(k)]


def _u8(rgb):
    from pipeline import to_uint8
    return np.ascontiguousarray(to_uint8(rgb))


class Gpep:
    """The authors' function on this image; their 8-bit output / 255."""

    def __init__(self):
        f = gpep_file()
        if f is None:
            raise FileNotFoundError("; ".join(missing("gpep_copd")))
        spec = importlib.util.spec_from_file_location("gpep_copd_official", f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        self._f = m.gpep_decolorization_copd

    def __call__(self, rgb):
        bgr = np.ascontiguousarray(_u8(rgb)[:, :, ::-1])
        return np.asarray(self._f(bgr), np.float64) / 255.0


def _load_tar(f, device):
    import torch
    try:
        return torch.load(f, map_location=device, weights_only=True)     # tensors only: runs no code
    except Exception as e:
        raise RuntimeError(f"{f.name} could not be read as plain weights ({type(e).__name__}: {str(e)[:200]}). "
                           "Nothing was executed.") from None


def _plain(sd):
    return {(k[7:] if k.startswith("module.") else k): v for k, v in sd.items()}      # saved from DataParallel


class _Net:
    """DeColorful-Net's two networks and its style proxies on one device."""

    def __init__(self, device):
        import torch
        if missing("dcn_a"):
            raise FileNotFoundError("; ".join(missing("dcn_a")))
        root = dcn_file().parent.parent
        sys.path.insert(0, str(root))
        try:
            net = importlib.import_module("models.network")
        finally:
            sys.path.remove(str(root))
        net.VGG19.load_model = lambda self, model_file: None              # see the module docstring
        self.torch, self.device = torch, device
        s1 = _load_tar(find("step1.pth.tar"), device)
        s2 = _load_tar(find("step2_best.pth.tar"), device)
        self.enc = net.Encoder(DIM, N_STYLE, N_OBJ).to(device).eval()
        self.enc.load_state_dict(_plain(s1["state_dict"]))
        self.grid = net.RGB2GRAY(DIM).to(device).eval()
        self.grid.load_state_dict(_plain(s2["state_dict"]))
        self.prox = torch.nn.functional.normalize(s1["state_dict_loss"]["proxies"].to(device).float(), p=2, dim=1)

    def __call__(self, rgb8, style):
        from PIL import Image
        torch = self.torch
        im = Image.fromarray(rgb8)
        t = lambda a: torch.from_numpy(np.array(a, np.float32) / 255.0).to(self.device)
        x = t(im.resize((SIDE, SIDE), Image.BILINEAR)).permute(2, 0, 1)[None]     # torchvision Resize's default
        y = t(im.convert("L").resize((SIDE, SIDE), Image.BILINEAR))[None, None]
        full = t(rgb8).permute(2, 0, 1)[None]
        with torch.no_grad():
            src, _, obj = self.enc(y)
            k = int(obj.argmax(1))
            out, _ = self.grid(x, src, self.prox[style * N_OBJ + k][None], y, full)
        g = out[0, 0].float().cpu().numpy().astype(np.float64)
        return np.floor(np.clip(g, 0, 1) * 255.0) / 255.0, OBJECTS[k]             # 8 bits, as their test.py


class DeColorfulNet:
    def __init__(self, key, device=None):
        import torch
        device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        if device not in _NETS:
            _NETS[device] = _Net(device)
        self.net, self.style, self.last_object = _NETS[device], STYLE[key], None

    def __call__(self, rgb):
        g, self.last_object = self.net(_u8(rgb), self.style)
        return g


def get(key, device=None):
    return Gpep() if key == "gpep_copd" else DeColorfulNet(key, device)


# ------------------------------------------------------------------------------------------ checks
def check():
    ok = True
    for k, lab in LABELS.items():
        miss = missing(k)
        if miss:
            ok = False
            print(f"[MISSING] {lab}: " + "; ".join(miss))
            continue
        try:
            f = get(k)
            rng = np.random.default_rng(0)
            img = np.clip(np.linspace(0, 255, 200)[None, :, None] * rng.random(3) + rng.integers(0, 60, (150, 200, 3)), 0, 255).astype(np.uint8)
            g = f(img)
            assert g.shape == (150, 200) and np.isfinite(g).all() and 0 <= g.min() and g.max() <= 1, "bad output"
            print(f"[OK]      {lab}: output {g.shape}, range {g.min():.3f}-{g.max():.3f}"
                  + (f", device {f.net.device}, object class '{f.last_object}'" if hasattr(f, "net") else ""))
        except Exception as e:
            ok = False
            print(f"[FAILED]  {lab}: {type(e).__name__}: {e}")
    if not missing("gpep_copd"):
        shipped_gpep()
    print("\nReady." if ok else
          "\nNot complete: the methods marked above are left out of the test-set tables until they are ready.")
    return ok


def shipped_gpep():
    """GPEP/COPD: does the code here reproduce the grey pictures its authors ship with it?"""
    from PIL import Image
    root = gpep_file().parent.parent
    f, n, worst, mean = get("gpep_copd"), 0, 0, []
    for p in sorted((root / "dataset").rglob("*.png")):
        r = list((root / "results").rglob(f"{p.stem}-max-entropy-ec-color250-gray.png"))
        if not r:
            continue
        with Image.open(p) as im, Image.open(r[0]) as ref:
            a, b = np.asarray(im.convert("RGB"), np.uint8), np.asarray(ref.convert("L"), np.float64)
        if a.shape[:2] != b.shape:
            continue
        d = np.abs(f(a) * 255.0 - b)
        n, worst = n + 1, max(worst, float(d.max()))
        mean.append(float(d.mean()))
    print(f"          its authors' own example outputs: {n} compared, mean difference {np.mean(mean):.3f} of 255 grey levels, "
          f"largest {worst:.0f}" if n else "          (no example outputs found to compare with)")


def export(force=False):
    """Grey pictures (8 bits, lossless PNG) of every test image; evaluate_test.py and qualitative.py read them."""
    import glob
    from PIL import Image
    import m2common as mc
    from evaluate_test import SETS
    keys, log = available(), []
    for k in LABELS:
        for m in ([] if k in keys else missing(k)):
            print(f"left out: {LABELS[k]} -- {m}")
    for k in keys:
        f = None
        for s, d in SETS.items():
            out = paths.ensure(paths.OUT / "external_outputs" / k / s)
            files = sorted(glob.glob(str(paths.ROOT / d / "*.png")))
            for p in files:
                dst = out / (Path(p).stem + ".png")
                if dst.exists() and not force:
                    continue
                f = f or get(k)
                with Image.open(p) as im:
                    g = f(np.asarray(im.convert("RGB"), np.uint8))
                Image.fromarray(np.floor(g * 255.0 + 0.5).astype(np.uint8)).save(dst)
                log.append({"method": k, "set": s, "image": os.path.basename(p), "object_class": getattr(f, "last_object", "") or ""})
            print(f"  {LABELS[k]}, {s}: {len(files)} pictures", flush=True)
    if log:
        mc.write_rows(paths.OUT / "external_outputs" / "made.csv", log)
    return keys


def time_gpu(sizes=(256, 512, 1024), n=50, warm=10):
    """Whole call on the GPU, upload and download included; same CSV columns as bench_pipeline.py."""
    import glob
    import time
    import torch
    from PIL import Image
    import m2common as mc
    if not torch.cuda.is_available() or missing("dcn_a"):
        print("not run: no GPU, or DeColorful-Net is not complete")
        return
    f = get("dcn_a", "cuda")
    files = sorted(glob.glob(str(paths.ROOT / "data" / "Color250_rgb" / "*.png")))[:8]
    rows = []
    for s in sizes:
        fr = [np.asarray(Image.open(p).convert("RGB").resize((s, s), Image.BILINEAR), np.uint8) for p in files]
        t = []
        for k in range(warm + n):
            t0 = time.perf_counter()
            f(fr[k % len(fr)])
            torch.cuda.synchronize()
            if k >= warm:
                t.append((time.perf_counter() - t0) * 1e3)
        q = max(1, n // 4)
        rows.append({"label": "pc-GPU", "method": "decolorful_net", "size": s, "threads": "GPU", "stage": "total", "n": n,
                     "median_ms": float(np.median(t)), "p95_ms": float(np.percentile(t, 95)), "mean_ms": float(np.mean(t)),
                     "sd_ms": float(np.std(t, ddof=1)), "min_ms": min(t), "max_ms": max(t), "fps_at_median": 1e3 / float(np.median(t)),
                     "drift_last_vs_first_quarter": float(np.median(t[-q:]) / np.median(t[:q]) - 1), "throttle_flag": False})
        print(f"  DeColorful-Net, GPU, {s}px: {rows[-1]['median_ms']:.2f} ms")
    mc.write_rows(paths.results_dir("timing") / paths.stamped("bench_pc-GPU.csv").name, rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--time-gpu", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--force", action="store_true", help="with --export: make the pictures again")
    a = ap.parse_args()
    if a.export:
        export(a.force)
    elif a.time_gpu:
        time_gpu()
    else:
        sys.exit(0 if check() else 1)
