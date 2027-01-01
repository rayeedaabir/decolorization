"""paper_checks.py -- small checks quoted in the article (made after the test results: post hoc).

Nothing of the method changes. Four questions a reader may ask, answered from the existing files:

  lists.csv        the five frozen lists (seeds 0-4) on the test sets: mean E of each, and against the best
                   method of other authors
  wins.csv         on how many images the frozen method is above/below other methods (distinct images only)
  pruning.csv      how many of the 96 weightings are left after each of the two bounds of fastpath.py
                   (299 test images, native resolution); pruning_per_image.csv
  single_tau.csv   mean Kendall tau-b between E at ONE threshold and the observers of Cadik's study, thresholds
                   1-15, 24 images. Lu et al. (2014, Tables 4 and 5) report 0.38-0.43 for thresholds 4-9 on
                   these images; E here is metrics.py (4,000 pairs, seed 0)

    python src/paper_checks.py                 # about 1 minute
    python src/paper_checks.py --out FOLDER

Writes results/CHECKS/.
"""
import argparse
import csv
import glob
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np                                               # noqa: E402
from PIL import Image                                            # noqa: E402

RES = HERE.parent / "results"
OURS, LITE, GP = "Proposed (frozen) s0", "Proposed, RGB only (frozen)", "GPEP/COPD 2026"
SETS = {"Color250": "data/Color250_rgb", "Cadik": "data/Cadik_rgb", "Kodak-24": "data/Kodak"}
FILE_KEY = {"c2g_": "Gooch 2005", "cie_y": "CIE Y", "grundland07": "Grundland 2007", "bala04": "Bala 2004",
            "coloroid": "Neumann 2007", "rasche05": "Rasche 2005", "smith08": "Smith 2008"}


def rows_of(f):
    with open(f, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write(f, rows):
    with open(f, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"{f.name}: {len(rows)} rows")


def per_image(s):
    d = {}
    for r in rows_of(RES / "TEST" / f"per_image_{s}.csv"):
        d.setdefault(r["method"], {})[r["image"]] = float(r["E"])
    dup = {r["image"] for r in rows_of(RES / "TEST" / f"duplicates_{s}.csv")} if (RES / "TEST" / f"duplicates_{s}.csv").exists() else set()
    return d, dup


def lists_and_wins(out):
    L, W = [], []
    for s in SETS:
        d, dup = per_image(s)
        full = {m: v for m, v in d.items() if len(v) == len(d[OURS])}
        mean = {m: float(np.mean(list(v.values()))) for m, v in full.items()}
        other = {m: v for m, v in full.items() if not m.startswith("Proposed")}
        best = max(other, key=lambda m: mean[m])
        e5 = [mean[f"Proposed (frozen) s{k}"] for k in range(5)]
        L.append({"set": s, **{f"seed{k}": round(e5[k], 6) for k in range(5)}, "mean": round(float(np.mean(e5)), 6), "sd": round(float(np.std(e5, ddof=1)), 6),
                  "rgb_only_seed0": round(mean[LITE], 6), "best_other": best, "E_best_other": round(mean[best], 6), "lists_above_best_other": sum(x > mean[best] for x in e5)})
        im = [i for i in d[OURS] if i not in dup]
        o = d[OURS]
        W.append({"set": s, "distinct_images": len(im), "above_gpep": sum(o[i] > d[GP][i] for i in im), "above_rgb_only": sum(o[i] > d[LITE][i] for i in im), "below_rgb_only": sum(o[i] < d[LITE][i] for i in im), "below_bt709": sum(o[i] < d["BT.709"][i] for i in im),
                  "above_every_other_method": sum(o[i] > max(v[i] for v in other.values()) for i in im)})
    write(out / "lists.csv", L); write(out / "wins.csv", W)


def pruning(out):
    import fastpath
    import lu_rt
    import pipeline
    F = pipeline.Decolorizer.load(str(HERE.parent / "models" / "final_np.npz"), fast=True).fast
    seen = []
    orig = np.flatnonzero

    def stages(img):
        """fastpath.pick, step by step, with the number of weightings left after each bound."""
        cm = F.cues(img, pipeline.chroma_cue)
        idx, i, j = fastpath._plan(*img.shape[:2])
        c = img.reshape(-1, 3)[idx].astype(np.float64) / 255.0
        lab = lu_rt._lab(c)
        d = np.sqrt(((lab[i] - lab[j]) ** 2).sum(1)) / 100.0
        s = np.column_stack([c, cm.at(idx)])
        diff, n, S = s[i] - s[j], len(d), lu_rt.SIGMA
        b = (d / S).astype(np.float32)
        A = np.abs(diff.astype(np.float32) @ F.wf)
        M = diff.T @ diff / (n * S * S)
        cross = 2.0 * (b @ A).astype(np.float64) / n
        q = cross - ((F.w @ M) * F.w).sum(1)
        err = 5e-4 * cross + 1e-6
        keep = orig(q + err + np.log(2.0) >= (q - err).max())
        left2 = len(keep)
        if len(keep) > 1:
            X = np.minimum(A[:, keep] * (4.0 * fastpath._TW) * b[:, None], np.float32(fastpath._TX * fastpath._TW))
            cell = X.astype(np.intp)
            up = fastpath._UP.take(cell).mean(0, dtype=np.float64)
            low = up - fastpath._WIDTH.take(cell).mean(0, dtype=np.float64)
            e2 = err[keep] + 1e-4
            left2 = int((q[keep] + up + e2 >= (q[keep] + low - e2).max()).sum())
        return len(keep), left2

    for s, folder in SETS.items():
        for f in sorted(glob.glob(str(HERE.parent / folder / "*.png"))):
            with Image.open(f) as im:
                a, b = stages(np.ascontiguousarray(np.asarray(im.convert("RGB"), np.uint8)))
            seen.append({"set": s, "image": os.path.basename(f), "left_after_bound": a, "left_after_table": b})
    write(out / "pruning_per_image.csv", seen)
    a, b = (np.array([r[k] for r in seen]) for k in ("left_after_bound", "left_after_table"))
    write(out / "pruning.csv", [{"images": len(seen), "weightings": len(F.w), "mean_left_after_bound": a.mean(), "median_left_after_bound": np.median(a), "max_left_after_bound": a.max(),
                                 "mean_left_after_table": b.mean(), "median_left_after_table": np.median(b), "max_left_after_table": b.max(), "pct_one_left": 100 * (b == 1).mean()}])


def single_tau(out):
    from scipy.stats import kendalltau
    from fast_metrics import ContrastScorer
    H = {}
    for r in rows_of(RES / "E4" / "human_scores.csv"):
        H.setdefault(r["experiment"], {}).setdefault(r["image"], {})[r["method"]] = float(r["published_score"])
    images = sorted(next(iter(H.values())))
    E = {}
    for name in images:
        with Image.open(HERE.parent / "data" / "Cadik_rgb" / f"{name}.png") as im:
            rgb = np.asarray(im.convert("RGB"), np.uint8) / 255.0
        sc = {t: ContrastScorer(rgb, taus=[t]) for t in range(1, 16)}
        full = ContrastScorer(rgb)
        for f in glob.glob(str(HERE.parent / "data" / "Cadik" / name / "*")):
            for k, m in FILE_KEY.items():
                if k in os.path.basename(f).lower():
                    with Image.open(f) as im:
                        g = np.asarray(im.convert("L"), np.float64) / 255.0
                    E[name, m] = {**{t: s.E(g) for t, s in sc.items()}, "1-40": full.E(g)}
    rows = []
    for t in list(range(1, 16)) + ["1-40"]:
        r = {"threshold": t, "images": len(images)}
        for e, h in H.items():
            r[e] = float(np.mean([kendalltau([E[i, m][t] for m in h[i]], list(h[i].values())).statistic for i in images]))
        rows.append(r)
    write(out / "single_tau.csv", rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    out = Path(a.out) if a.out else RES / "CHECKS"
    out.mkdir(parents=True, exist_ok=True)
    lists_and_wins(out); pruning(out); single_tau(out)
    print(f"written to {out}")


if __name__ == "__main__":
    main()
