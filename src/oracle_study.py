"""oracle_study.py -- ablation D6: how good is the oracle search?

For every development image (or --n of them, stratified by source) the oracle E found by
each search budget is compared with a dense grid over the simplex (step 0.05, 1,771
weightings, full metric each): the reference "truth" of table D6.

    python src/oracle_study.py                 # all 1,670 dev images
    python src/oracle_study.py --n 300         # a stratified subset (quicker)

Columns: mean oracle E, time per image, agreement with the grid (% of images within
0.002 E of the grid optimum), mean shortfall, paired Wilcoxon vs the grid (Holm).
Writes results/D6/ (per_image.csv, table.csv, table.md).
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import argparse                                   # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import codebook_v2 as cbk                         # noqa: E402
import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import stats_tools as stt                         # noqa: E402
from targets_v2 import image_seed, search         # noqa: E402

VARIANTS = [("Dirichlet 150 + 50 hill-climb (used for the targets)", 150, 50),
            ("Dirichlet 500", 500, 0), ("Dirichlet 2000", 2000, 0),
            ("Dirichlet 2000 + 50 hill-climb", 2000, 50)]
GRID = "Dense simplex grid, step 0.05 (reference truth)"
EPS = 0.002


def _job(args):
    img_file, i, path, cues = args
    imgs = np.load(img_file, mmap_mode="r")
    sc = mc.ImageScorer(imgs[i], cues, quick=True, full=True, iso=False)
    bt = mc.bt709_weights(cues)
    out = {}
    for v, (name, ns, hs) in enumerate(VARIANTS):
        rng = np.random.default_rng(image_seed(v, path))
        t0 = time.perf_counter()
        _, e, _, _ = search(sc, len(cues), bt, rng, ns, hs)
        out[name] = (e, time.perf_counter() - t0)
    t0 = time.perf_counter()
    G = cbk.lattice(len(cues), 20)
    eg = max(max(sc.f.E(sc.gray(w)) for w in G), sc.f.E(sc.gray(bt)))
    out[GRID] = (eg, time.perf_counter() - t0)
    return i, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=0, help="stratified subset size (0 = all)")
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
    print(f"D6: {len(idx)} images, {len(VARIANTS) + 1} searches each, {PLAN.workers} workers")
    jobs = [(str(pool.img_file), int(i), pool.paths[i], cues) for i in idx]
    res = dict(mc.pmap(_job, jobs, PLAN.workers, "oracle study"))
    names = [v[0] for v in VARIANTS] + [GRID]
    E = {n: np.array([res[i][n][0] for i in idx]) for n in names}
    T = {n: np.array([res[i][n][1] for i in idx]) for n in names}
    rows = [{"image": pool.paths[i], "source": pool.src[i], **{f"E | {n}": res[i][n][0] for n in names},
             **{f"s | {n}": res[i][n][1] for n in names}} for i in idx]
    out = paths.results_dir("D6")
    mc.write_rows(out / "per_image.csv", rows)
    tests = [stt.paired_compare(E[n], E[GRID]) for n in names[:-1]]
    adj = stt.holm([t["p"] for t in tests])
    table = []
    for k, n in enumerate(names):
        r = {"oracle": n, "n_images": len(idx), "mean_E": float(E[n].mean()), "sd_E": float(E[n].std(ddof=1)),
             "s_per_image": float(T[n].mean()),
             "agree_pct": float(np.mean(E[n] >= E[GRID] - EPS) * 100),
             "mean_shortfall_vs_grid": float((E[GRID] - E[n]).mean())}
        if k < len(tests):
            r.update(p_holm_vs_grid=float(adj[k]), r_vs_grid=tests[k]["r"])
        table.append(r)
    mc.write_rows(out / "table.csv", table)
    L = ["# D6 -- Oracle search", "", f"_oracle_study.py, {time.strftime('%d %b %Y %H:%M')}; {len(idx)} development "
         f"images, 256x256, full metric; cues R,G,B,CHROMA; every search keeps BT.709 if it scores higher. "
         f"Agreement = within {EPS} E of the grid optimum. Time = one worker process, one thread._", "",
         "| Oracle | Mean oracle E (± sd) | Time / image (s) | Agreement with grid (%) | Mean shortfall vs grid | "
         "p vs grid (Holm) | r |", "|---|---|---|---|---|---|---|"]
    for t in table:
        p = stt.fmt_p(t["p_holm_vs_grid"]) if "p_holm_vs_grid" in t else "—"
        r = f"{t['r_vs_grid']:.3f}" if "r_vs_grid" in t else "—"
        L.append(f"| {t['oracle']} | {t['mean_E']:.4f} ± {t['sd_E']:.4f} | {t['s_per_image']:.2f} | "
                 f"{t['agree_pct']:.1f} | {t['mean_shortfall_vs_grid']:.4f} | {p} | {r} |")
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
