"""theory_stats.py -- the E-score over the weights: studies S1 and S2.

S1  Non-concavity of E over the weight simplex. Per development image:
    300 random weightings, hill-climbing from the 10 best, local maxima merged when closer
    than 0.2 in L1 ("separated" otherwise). Reported: share of images with >= 2 separated
    maxima within 0.002 E of the best; L1 distance between the two best separated maxima;
    valley depth E(best) - E(midpoint); share of images whose midpoint is below both.
    Also writes the E landscape over a 2-D slice of the simplex (the triangle through the
    two best maxima and BT.709) for the 4 images with the deepest valleys: CSV + PNG.
S2  Quantisation bound (Proposition 3). Local Lipschitz constant of E in L1 per image
    (95th percentile of |dE| / ||dw||_1 over 100 nearby pairs); median and 95th percentile
    over images; mean L1 distance from each held-out image's oracle weighting to the
    nearest prototype of the reference codebook (K = 16, per seed); bound = L x distance,
    compared with the observed oracle - ceiling gap. Needs the REF study to have run.

    python src/theory_stats.py                  # all dev images
    python src/theory_stats.py --n 400          # stratified subset

Writes results/S1/ and results/S2/ (table.csv, table.md, per_image.csv, figures).
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import argparse                                   # noqa: E402
import json                                       # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
from targets_v2 import image_seed                 # noqa: E402

EPS, SEP = 0.002, 0.2


def _job(args):
    img_file, i, path, cues = args
    imgs = np.load(img_file, mmap_mode="r")
    sc = mc.ImageScorer(imgs[i], cues, quick=False, full=True, iso=False)
    E = lambda w: sc.f.E(sc.gray(w))
    k = len(cues)
    rng = np.random.default_rng(image_seed(7, path))
    W = rng.dirichlet(np.ones(k), 300)
    e0 = np.array([E(w) for w in W])
    maxima = []
    for j in np.argsort(-e0)[:10]:
        w, e = W[j], e0[j]
        for _ in range(30):
            c = mc.project(np.abs(w + rng.normal(0, 0.05, k)))[0]
            ec = E(c)
            if ec > e:
                w, e = c, ec
        maxima.append((e, w))
    maxima.sort(key=lambda t: -t[0])
    sep = []
    for e, w in maxima:
        if all(np.abs(w - w2).sum() > SEP for _, w2 in sep):
            sep.append((e, w))
    best = sep[0][0]
    r = {"i": i, "E_best": best, "n_sep": len(sep), "n_within": sum(e >= best - EPS for e, _ in sep)}
    if len(sep) >= 2:
        (e1, w1), (e2, w2) = sep[0], sep[1]
        em = E((w1 + w2) / 2)
        r.update(L1_two_best=float(np.abs(w1 - w2).sum()), valley=float(e1 - em),
                 mid_below_both=int(em < min(e1, e2)), w1=w1.tolist(), w2=w2.tolist())
    # S2: local Lipschitz constant in L1
    ratios = []
    for _ in range(100):
        w = rng.dirichlet(np.ones(k))
        w2 = mc.project(np.abs(w + rng.normal(0, 0.03, k)))[0]
        d = np.abs(w - w2).sum()
        if d > 1e-6:
            ratios.append(abs(E(w) - E(w2)) / d)
    r["lipschitz"] = float(np.percentile(ratios, 95))
    return r


def landscape(pool, i, cues, w1, w2, out, res=40):
    """E over the triangle (w1, w2, third vertex); CSV + PNG."""
    bt = mc.bt709_weights(cues)
    third = bt if min(np.abs(bt - w1).sum(), np.abs(bt - w2).sum()) > SEP else np.eye(len(cues))[-1]
    sc = mc.ImageScorer(np.array(pool.imgs[i]), cues, quick=False, full=True, iso=False)
    pts = []
    for a in range(res + 1):
        for b in range(res + 1 - a):
            c = res - a - b
            w = (a * np.asarray(w1) + b * np.asarray(w2) + c * third) / res
            pts.append((a / res, b / res, c / res, sc.f.E(sc.gray(w))))
    name = pool.paths[i].replace("\\", "/").split("/")[-1].rsplit(".", 1)[0]
    mc.write_rows(out / f"landscape_{name}.csv", [dict(a_w1=p[0], b_w2=p[1], c_third=p[2], E=p[3]) for p in pts])
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.tri as mtri
        P = np.array(pts)
        x = P[:, 1] + 0.5 * P[:, 2]
        y = P[:, 2] * np.sqrt(3) / 2
        fig, ax = plt.subplots(figsize=(4.2, 3.8))
        tc = ax.tricontourf(mtri.Triangulation(x, y), P[:, 3], levels=20, cmap="viridis")
        fig.colorbar(tc, ax=ax, label="E-score")
        for (xx, yy, lab) in ((0, 0, "max 1"), (1, 0, "max 2"), (0.5, np.sqrt(3) / 2, "BT.709" if third is bt else "CHROMA")):
            ax.annotate(lab, (xx, yy), ha="center", va="bottom" if yy > 0 else "top", fontsize=8)
        ax.set_axis_off()
        ax.set_title(name, fontsize=9, pad=16)
        fig.tight_layout()
        fig.savefig(out / f"landscape_{name}.png", dpi=200)
        plt.close(fig)
    except Exception as e:
        print(f"  (figure not drawn: {e})")
    return name


def s2_bound(pool, lips, cues):
    """Distances to the nearest prototype and the observed gap, from the REF runs."""
    import ablate
    T = mc.load_targets(mc.default_targets(cues), pool, cues)
    dists, gaps, seeds = [], [], []
    for s in range(5):
        f = ablate.part_file(dict(ablate.REF), s, "dev")
        if not f.exists():
            continue
        part = json.loads(f.read_text(encoding="utf-8"))
        P = np.load(paths.ROOT / part["meta"]["codebook"], allow_pickle=True)["protos"]
        index = {p: k for k, p in enumerate(pool.paths)}
        for r in part["rows"]:
            k = index[r["image"]]
            dists.append(np.abs(P - T["W"][k]).sum(1).min())
            gaps.append(r["E_oracle"] - r["E_ceiling"])
        seeds.append(s)
    if not seeds:
        return None
    L = np.array(lips)
    d, g = float(np.mean(dists)), float(np.mean(gaps))
    return {"seeds_used": seeds, "n_heldout_rows": len(dists),
            "L_median": float(np.median(L)), "L_p95": float(np.percentile(L, 95)),
            "mean_min_L1_to_prototype": d, "bound_median_L": float(np.median(L)) * d,
            "bound_p95_L": float(np.percentile(L, 95)) * d, "observed_oracle_minus_ceiling": g}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    cues = mc.REF_CUES
    pool = mc.dev_pool(PLAN.workers)
    idx = np.arange(len(pool))
    if a.n and a.n < len(pool):
        rng = np.random.default_rng(0)
        idx = np.sort(np.concatenate([rng.choice(np.where(pool.src == s)[0],
                                                 max(1, round(a.n * np.mean(pool.src == s))), replace=False)
                                      for s in mc.SOURCES]))
    print(f"S1/S2: {len(idx)} images, {PLAN.workers} workers")
    res = list(mc.pmap(_job, [(str(pool.img_file), int(i), pool.paths[i], cues) for i in idx],
                       PLAN.workers, "S1/S2"))
    out1 = paths.results_dir("S1")
    mc.write_rows(out1 / "per_image.csv", [{k: v for k, v in r.items() if k not in ("w1", "w2")} |
                                           {"image": pool.paths[r["i"]], "source": pool.src[r["i"]]} for r in res])
    two = [r for r in res if r["n_sep"] >= 2]
    s1 = {"n_images": len(res),
          "pct_ge2_within_eps": 100 * float(np.mean([r["n_within"] >= 2 for r in res])),
          "pct_ge2_separated": 100 * len(two) / len(res),
          "mean_L1_two_best": float(np.mean([r["L1_two_best"] for r in two])) if two else float("nan"),
          "mean_valley_depth": float(np.mean([r["valley"] for r in two])) if two else float("nan"),
          "pct_mid_below_both": 100 * float(np.mean([r["mid_below_both"] for r in two])) if two else float("nan")}
    by_src = {s: 100 * float(np.mean([r["n_within"] >= 2 for r in res if pool.src[r["i"]] == s])) for s in mc.SOURCES}
    mc.write_rows(out1 / "table.csv", [s1])
    figs = [landscape(pool, r["i"], cues, r["w1"], r["w2"], out1)
            for r in sorted(two, key=lambda r: -r["valley"])[:4]]
    L = ["# S1 -- Direct evidence of non-concavity", "",
         f"_theory_stats.py, {time.strftime('%d %b %Y %H:%M')}; {len(res)} development images, 256x256, full "
         f"metric; 300 random weightings + hill-climbing from the 10 best; maxima merged within L1 {SEP}; "
         f"epsilon = {EPS}._", "", "| Quantity (over dev pool) | Value |", "|---|---|",
         f"| Images with >= 2 separated local maxima within epsilon = {EPS} of best (%) | {s1['pct_ge2_within_eps']:.1f} |",
         f"| Images with >= 2 separated local maxima at all (%) | {s1['pct_ge2_separated']:.1f} |",
         f"| Mean L1 distance between the two best separated maxima | {s1['mean_L1_two_best']:.3f} |",
         f"| Mean valley depth: E(best) - E(midpoint of the two maxima) | {s1['mean_valley_depth']:.4f} |",
         f"| Images where E(midpoint) < E(both maxima) (%) | {s1['pct_mid_below_both']:.1f} |", "",
         "By source (% with >= 2 maxima within epsilon): " + ", ".join(f"{k} {v:.1f}" for k, v in by_src.items()),
         "", "Landscape figures (2-D slice through the two best maxima): " + ", ".join(f"landscape_{f}.png" for f in figs)]
    (out1 / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    b = s2_bound(pool, [r["lipschitz"] for r in res], cues)
    out2 = paths.results_dir("S2")
    if b is None:
        print("S2: the REF study has not run yet -- run 'ablate.py --study REF' and then this script again")
        return
    mc.write_rows(out2 / "table.csv", [b])
    L2 = ["# S2 -- Quantisation bound (Proposition 3)", "",
          f"_theory_stats.py, {time.strftime('%d %b %Y %H:%M')}; local Lipschitz constant of E in L1 per image = "
          f"95th percentile of |dE|/||dw||_1 over 100 nearby pairs ({len(res)} images); distances and gaps from the "
          f"REF held-out rows (seeds {b['seeds_used']}, {b['n_heldout_rows']} image-seed rows)._", "",
          "| Quantity | Value |", "|---|---|",
          f"| Empirical Lipschitz constant L of E w.r.t. L1 (median / 95th pct. over images) | {b['L_median']:.4f} / {b['L_p95']:.4f} |",
          f"| Mean min_j ||w*_i - p_j||_1 at K = 16 | {b['mean_min_L1_to_prototype']:.4f} |",
          f"| Bound L x mean distance (median L / 95th-pct. L) | {b['bound_median_L']:.4f} / {b['bound_p95_L']:.4f} |",
          f"| Observed oracle - ceiling gap | {b['observed_oracle_minus_ceiling']:.4f} |"]
    (out2 / "table.md").write_text("\n".join(L2) + "\n", encoding="utf-8")
    print("\n".join(L2))


if __name__ == "__main__":
    main()
