"""test_diagnostics.py -- facts about the test sets

1. Clipping. The affine weights may be negative, so the weighted sum can leave [0, 1] and is clipped. How
   much of a picture is clipped? One row per test set for the method and for the RGB-only variant, all five
   frozen seeds. BT.709 and both forms of Lu RT are convex: they cannot clip.
2. The same photo in two test sets. Every pair of pictures from two different sets is compared (32 x 32
   grey thumbnails, correlation > 0.98 in either orientation of size; the pictures found are named).

3. What would less clipping cost? The frozen method with ONE change: a weighting that
   clips more than 10 % of the 4,096 sampled pixels may not be chosen (lu_rt.py's cap, value fixed before the run;
   A3 tried 10, 5 and 2 % on development images). Same list, same energy, five seeds; not a replacement of the method.

Post hoc: nothing is chosen here, no score of the test-set tables changes.

    python src/test_diagnostics.py --nr        # with NIQE and BRISQUE (pyiqa); a few minutes
Writes results/TESTDIAG/clipping_per_image.csv, clipping.csv, overlap.csv, cap10_per_image.csv, cap10.csv, table.md.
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
import stats_tools as stt                         # noqa: E402

CAP = 0.10
CAP_METRICS = (("E", True), ("CCPR", True), ("CCFR", True), ("CCPR_iso", True), ("NIQE", False), ("BRISQUE", False), ("clipped_pct", False))
SETS = {"Color250": "data/Color250_rgb", "Cadik": "data/Cadik_rgb", "Kodak-24": "data/Kodak"}
SEEDS = 5
_D = {}


def nr_scores(g):
    """NIQE and BRISQUE of one grey image, as evaluate_test.add_nr computes them."""
    import torch
    if "nr" not in _D:
        import pyiqa
        _D["nr"] = [pyiqa.create_metric(m, device="cpu") for m in ("niqe", "brisque")]
    x = torch.from_numpy(np.clip(g, 0, 1)).float()[None, None].repeat(1, 3, 1, 1)
    if min(g.shape) < 192:
        x = torch.nn.functional.interpolate(x, scale_factor=192 / min(g.shape), mode="bicubic").clamp(0, 1)
    with torch.no_grad():
        return [float(m(x)) for m in _D["nr"]]


def _cap_job(img, name, nr):
    """The frozen method and the same method with the cap, on one picture: one row per seed and arm."""
    import copy
    import pipeline
    from fast_metrics import ContrastScorer
    rgb = img / 255.0
    full, iso, memo, rows = ContrastScorer(rgb), mc.IsoScorer(rgb, dL=2.0), {}, []
    for sd in range(SEEDS):
        n = paths.FROZEN / f"final_s{sd}_np.npz"
        if n not in _D:
            continue
        d = _D[n]
        if (n, "cap") not in _D:
            c = copy.copy(d)
            c.selector = copy.copy(d.selector)
            c.selector.cap = CAP
            _D[n, "cap"] = c
        st = d.cues(img)
        for arm, m in (("frozen", d), ("cap", _D[n, "cap"])):
            j = int(m.select(img, st))
            if (sd, j) not in memo:
                g = pipeline.fuse(st, d.w[j])
                raw = np.tensordot(np.asarray(d.w[j], np.float64), st, 1)
                sc = full.scores(g)
                r = {"E": sc["E"], "CCPR": sc["CCPR"], "CCFR": sc["CCFR"], "CCPR_iso": iso.ccpr_iso(g),
                     "clipped_pct": 100 * float(((raw > 1 + 1e-9) | (raw < -1e-9)).mean())}
                if nr:
                    r["NIQE"], r["BRISQUE"] = nr_scores(g)
                memo[sd, j] = r
            rows.append({"image": name, "seed": sd, "arm": arm, "prototype": j, **memo[sd, j]})
    return rows


def _job(args):
    import cv2
    import pipeline
    from PIL import Image
    s, f, nr = args
    with Image.open(f) as im:
        img = np.ascontiguousarray(np.asarray(im.convert("RGB"), np.uint8))
    rows = []
    for v in ("final", "lite"):
        for sd in range(SEEDS):
            n = paths.FROZEN / f"{v}_s{sd}_np.npz"
            if not n.exists():
                continue
            if n not in _D:
                _D[n] = pipeline.Decolorizer.load(str(n))
            d = _D[n]
            st = d.cues(img)
            j = d.select(img, st)
            g = np.tensordot(np.asarray(d.w[j], np.float64), st, 1)          # the weighted sum before it is clipped
            rows.append({"set": s, "image": os.path.basename(f), "variant": v, "seed": sd, "prototype": int(j),
                         "above_1_pct": 100 * float((g > 1 + 1e-9).mean()), "below_0_pct": 100 * float((g < -1e-9).mean()),
                         "half_level_or_more_pct": 100 * float(((g > 1 + 0.5 / 255) | (g < -0.5 / 255)).mean())})
    cap = [{"set": s, **r} for r in _cap_job(img, os.path.basename(f), nr)]
    t = cv2.resize(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), (32, 32), interpolation=cv2.INTER_AREA).astype(np.float64).ravel()
    return rows, cap, (t - t.mean()) / (t.std() + 1e-9), img.shape[1::-1]


def cap_table(cap, dups):
    """One row per set and metric: the deployed file (seed 0), as in the test-set tables, with its paired test; the other seeds beside it."""
    rows = []
    for s in SETS:
        R = [r for r in cap if r["set"] == s]
        if not R:
            continue
        P = {}
        for r in R:
            P.setdefault(r["image"], {}).setdefault(r["arm"], {})[r["seed"]] = r
        imgs = sorted(P)
        uniq = [i for i in imgs if i not in dups.get(s, {})]
        changed = 100 * np.mean([P[i]["frozen"][sd]["prototype"] != P[i]["cap"][sd]["prototype"] for i in imgs for sd in P[i]["frozen"] if sd == 0])
        for m, high in CAP_METRICS:
            if m not in R[0]:
                continue
            v = {a: {i: float(P[i][a][0][m]) for i in imgs} for a in ("frozen", "cap")}
            sd_ = [float(np.nanmean([P[i]["cap"][k][m] - P[i]["frozen"][k][m] for i in imgs])) for k in sorted(P[imgs[0]]["frozen"])]
            c = stt.paired_compare(np.array([v["cap"][i] for i in uniq]), np.array([v["frozen"][i] for i in uniq]), high)
            rows.append({"set": s, "metric": m, "images": len(imgs), "images_tested": c["n"], "choice_changes_pct": changed,
                         "frozen": np.nanmean(list(v["frozen"].values())), "cap10": np.nanmean(list(v["cap"].values())),
                         "ci_lo": c["ci_lo"], "ci_hi": c["ci_hi"], "p": c["p"], "r": c["r"], "better_with_cap_pct": 100 * c["wins_a"] / max(1, c["n"]),
                         "diff_lowest_seed": min(sd_), "diff_highest_seed": max(sd_)})
    ok = [r for r in rows if r["metric"] != "clipped_pct" and np.isfinite(r["p"])]        # the clipped share falls by construction: not tested
    for r in rows:
        r["p_holm"] = float("nan")
    for r, p in zip(ok, stt.holm([r["p"] for r in ok])):
        r["p_holm"] = float(p)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", default="auto")
    ap.add_argument("--nr", action="store_true", help="also NIQE and BRISQUE (pyiqa)")
    a_ = ap.parse_args()
    if a_.nr:
        try:
            import pyiqa                          # noqa: F401
        except Exception as e:
            print(f"pyiqa cannot be loaded ({e}): the table is made without NIQE and BRISQUE")
            a_.nr = False
    jobs = [(s, f, a_.nr) for s, d in SETS.items() for f in sorted(glob.glob(str(paths.ROOT / d / "*.png")))]
    res = list(mc.pmap(_job, jobs, PLAN.workers, "test pictures", 4))
    rows = [r for x in res for r in x[0]]
    cap = [r for x in res for r in x[1]]
    out = paths.results_dir("TESTDIAG")
    mc.write_rows(out / "clipping_per_image.csv", rows)
    summ = []
    for s in SETS:
        for v, name in (("final", "Proposed (R, G, B, Chroma)"), ("lite", "RGB-only variant")):
            q = {}
            for r in rows:
                if r["set"] == s and r["variant"] == v:
                    q.setdefault(r["seed"], []).append((r["above_1_pct"] + r["below_0_pct"], r["above_1_pct"], r["below_0_pct"], r["half_level_or_more_pct"]))
            if not q:
                continue
            a = np.array(q[min(q)])                                          # the deployed file (seed 0), as in the test-set tables
            med = [float(np.median(np.array(x)[:, 0])) for x in q.values()]
            summ.append({"set": s, "method": name, "images": len(a), "median_pct": np.median(a[:, 0]), "mean_pct": a[:, 0].mean(),
                         "mean_above_1_pct": a[:, 1].mean(), "mean_below_0_pct": a[:, 2].mean(), "median_half_level_pct": np.median(a[:, 3]),
                         "images_over_10_pct": 100 * (a[:, 0] > 10).mean(), "images_over_25_pct": 100 * (a[:, 0] > 25).mean(),
                         "median_pct_lowest_seed": min(med), "median_pct_highest_seed": max(med), "seeds": len(med)})
    mc.write_rows(out / "clipping.csv", summ)
    mc.write_rows(out / "cap10_per_image.csv", cap)
    from evaluate_test import duplicates
    ct = cap_table(cap, {s: duplicates([j[1] for j in jobs if j[0] == s]) for s in SETS})
    mc.write_rows(out / "cap10.csv", ct)
    T = np.array([x[2] for x in res])
    C = T @ T.T / T.shape[1]
    dup = [{"set_a": jobs[i][0], "image_a": os.path.basename(jobs[i][1]), "size_a": "{}x{}".format(*res[i][3]), "set_b": jobs[k][0],
            "image_b": os.path.basename(jobs[k][1]), "size_b": "{}x{}".format(*res[k][3]), "correlation": C[i, k]}
           for i in range(len(jobs)) for k in range(i + 1, len(jobs)) if jobs[i][0] != jobs[k][0] and C[i, k] > 0.98]
    mc.write_rows(out / "overlap.csv", dup, ["set_a", "image_a", "size_a", "set_b", "image_b", "size_b", "correlation"])
    off = max((C[i, k] for i in range(len(jobs)) for k in range(i + 1, len(jobs)) if jobs[i][0] != jobs[k][0] and C[i, k] <= 0.98), default=float("nan"))
    L = ["# TESTDIAG -- Clipping, a cap on clipping, and photos shared by two test sets", "",
         f"_test_diagnostics.py, {time.strftime('%d %b %Y %H:%M')}. Post hoc; no score of the test-set tables changes._", "",
         "## Pixels clipped to 0 or 1", "",
         "The deployed file (seed 0), as in the test-set tables; in brackets the lowest and highest median of the five seeds. BT.709 and Lu RT are convex and cannot clip.", "",
         "| Test set | Method | Images | Clipped, median (%) [seeds] | Clipped, mean (%) | above 1 (%) | below 0 (%) | Off by half a grey level or more, median (%) | Images with > 10 % clipped (%) | Images with > 25 % clipped (%) |",
         "|" + "---|" * 10]
    L += [f"| {r['set']} | {r['method']} | {r['images']} | {r['median_pct']:.1f} [{r['median_pct_lowest_seed']:.1f}, {r['median_pct_highest_seed']:.1f}] | {r['mean_pct']:.1f} | {r['mean_above_1_pct']:.1f} | {r['mean_below_0_pct']:.1f} | "
          f"{r['median_half_level_pct']:.1f} | {r['images_over_10_pct']:.0f} | {r['images_over_25_pct']:.0f} |" for r in summ]
    N = {"CCPR_iso": "CCPR-iso", "clipped_pct": "Clipped pixels (%)"}
    L += ["", "## The frozen method with at most 10 % clipped pixels (post hoc, supplement)", "",
          "One change: a weighting that clips more than 10 % of the 4,096 sampled pixels may not be chosen. Same list (K = 96), same energy. "
          "The deployed file (seed 0), as in the test-set tables; test: Wilcoxon per picture (identical pictures once), Holm over all rows except the clipped share, "
          "which falls by construction. Lower is better for NIQE, BRISQUE and clipped pixels.", "",
          "| Test set | Metric | Frozen method | At most 10 % clipped | Difference [95 % CI] | Difference, lowest and highest of 5 seeds | p (Holm) | r | Pictures better with the cap (%) | Other weighting chosen (%) |",
          "|" + "---|" * 10]
    for r in ct:
        k = 2 if r["metric"] in ("NIQE", "BRISQUE", "clipped_pct") else 4
        L.append(f"| {r['set']} | {N.get(r['metric'], r['metric'])} | {r['frozen']:.{k}f} | {r['cap10']:.{k}f} | {r['cap10'] - r['frozen']:+.{k}f} [{r['ci_lo']:+.{k}f}, {r['ci_hi']:+.{k}f}] | {r['diff_lowest_seed']:+.{k}f}, {r['diff_highest_seed']:+.{k}f} | "
                 f"{stt.fmt_p(r['p_holm']) if np.isfinite(r['p_holm']) else 'not tested'} | {r['r']:.2f} | {r['better_with_cap_pct']:.0f} | {r['choice_changes_pct']:.0f} |")
    L += ["", "## The same photo in two test sets", ""]
    L += (["| Set A | Picture | Size | Set B | Picture | Size | Correlation of 32 x 32 grey thumbnails |", "|" + "---|" * 7]
          + [f"| {d['set_a']} | {d['image_a']} | {d['size_a']} | {d['set_b']} | {d['image_b']} | {d['size_b']} | {d['correlation']:.4f} |" for d in dup]
          if dup else ["None."])
    L += ["", f"Pairs above 0.98 are listed; the next highest correlation between two sets is {off:.3f}. The sets are scored separately and never pooled, so no test counts a photo twice."]
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
