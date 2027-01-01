"""targets_v2.py -- oracle targets for ANY cue bank.

The per-image best weighting ("oracle") that the codebook is clustered from. Same search as
cue_search.py (150 Dirichlet samples ranked on the quick metric, the winner rescored on
the full metric, then 50 hill-climbing steps on the full metric; each image its own seed),
with two differences:

  1. any cue bank, including INVCHROMA = 1 - CHROMA (ablation D1 needs it), computed with
     pipeline.cue_stack on the uint8 image -- the code the devices run;
  2. the oracle can never end below BT.709: if BT.709 scores higher on the full metric than
     the search's result, BT.709 is the oracle (column bt709_kept = 1). cue_search.py ended
     below BT.709 on 19 of 1,670 dev images.

The reference bank (R,G,B,CHROMA) has its targets from cue_search.py
(artifacts/targets/t_rgbchroma_dev.csv); the experiment code reads them with the same
BT.709 safeguard, so they need not be recomputed. ablate.py --study D1 calls this script's
search for the other banks automatically.

    python src/targets_v2.py --cues R,G,B,MSR,CHROMA                    # dev pool -> t_rgbmc_dev.csv
    python src/targets_v2.py --cues R,G,B,CHROMA --list splits/test_Color250.txt --analysis-only
         (test images: for G2 only, written to targets/analysis_only/, never used to train)
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import argparse                                   # noqa: E402
import csv                                        # noqa: E402
import hashlib                                    # noqa: E402
import os                                         # noqa: E402
import time                                       # noqa: E402
import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402


def image_seed(base_seed, path):
    """Identical to cue_search.image_seed (same per-image generator)."""
    h = hashlib.sha256(f"{base_seed}|{os.path.basename(path)}".encode()).digest()
    return int.from_bytes(h[:8], "little")


def search(sc, k, bt, rng, n_samples=150, hill_steps=50, hill_sigma=0.07, constraint="simplex"):
    """Oracle search on one ImageScorer. Returns (E_bt709, E_oracle, w, bt709_kept).

    E_bt709 is always plain BT.709 (the reporting baseline). The safeguard compares with
    BT.709 under the same fusion (for 'stretch': stretched BT.709)."""
    e_fixed = float(np.mean(sc.f.E(np.clip((sc.stack * bt[:, None, None]).sum(0), 0, 1))))
    e_bt_mode = sc.f.E(sc.gray(bt))
    best_w = bt.copy()
    best_q = sc.quick(best_w)
    for _ in range(n_samples):
        w = rng.dirichlet(np.ones(k))
        if constraint in mc.AFFINE:                      # allow negative weights, sum 1
            w = mc.project(w + rng.normal(0, 0.25, k), constraint)[0]
        q = sc.quick(w)
        if q > best_q:
            best_q, best_w = q, w
    best_e = sc.f.E(sc.gray(best_w))
    for _ in range(hill_steps):
        step = best_w + rng.normal(0, hill_sigma, k)
        cand = mc.project(step if constraint in mc.AFFINE else np.abs(step), constraint)[0]
        e = sc.f.E(sc.gray(cand))
        if e > best_e:
            best_e, best_w = e, cand
    kept = e_bt_mode > best_e
    if kept:
        best_e, best_w = e_bt_mode, bt.copy()
    return e_fixed, best_e, best_w, kept


def _job(args):
    img_file, i, path, cues, seed, n_samples, constraint = args
    imgs = np.load(img_file, mmap_mode="r")
    sc = mc.ImageScorer(imgs[i], cues, quick=True, full=True, iso=False,
                        mode="stretch" if constraint in mc.STRETCHED else "clip")
    rng = np.random.default_rng(image_seed(seed, path))
    return (i,) + search(sc, len(cues), mc.bt709_weights(cues), rng, n_samples, constraint=constraint)


def compute_targets(pool, cues, out, workers=1, seed=0, n_samples=150, constraint="simplex"):
    t0 = time.perf_counter()
    jobs = [(str(pool.img_file), i, p, cues, seed, n_samples, constraint) for i, p in enumerate(pool.paths)]
    res = sorted(mc.pmap(_job, jobs, workers, "oracle", chunksize=4))
    paths.ensure(os.path.dirname(os.path.abspath(out)))
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["path", "image"] + [f"w_{c}" for c in cues] + ["E_fixed", "E_oracle", "bt709_kept"])
        for i, ef, eo, wt, kept in res:
            p = pool.paths[i]
            w.writerow([p, os.path.basename(p)] + [round(float(v), 5) for v in wt] +
                       [round(ef, 4), round(eo, 4), int(kept)])
    ef = np.array([r[1] for r in res]); eo = np.array([r[2] for r in res])
    print(f"[oracle] {len(res)} images, cues {'+'.join(cues)}, constraint {constraint}, "
          f"{time.perf_counter() - t0:.0f} s")
    print(f"[oracle] mean E: BT.709 {ef.mean():.4f}, oracle {eo.mean():.4f} "
          f"({(eo - ef).mean() / ef.mean() * 100:+.2f} %), BT.709 kept on "
          f"{sum(r[4] for r in res)} image(s)")
    print(f"[oracle] wrote {paths.rel(out)}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cues", default="R,G,B,CHROMA")
    ap.add_argument("--list", default=None, help="image list (default: splits/dev_pool.txt)")
    ap.add_argument("--name", default=None, help="cache name for a non-dev list (e.g. Color250)")
    ap.add_argument("--analysis-only", action="store_true",
                    help="the list holds TEST images: allowed for G2 analysis only")
    ap.add_argument("--samples", type=int, default=150)
    ap.add_argument("--constraint", default="simplex", choices=mc.CONSTRAINTS)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", default="auto")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    cues = mc.parse_cues(a.cues)
    if a.list is None:
        pool = mc.dev_pool(PLAN.workers)
        out = a.out or mc.default_targets(cues, a.constraint)
    else:
        if not a.analysis_only:
            raise SystemExit("a non-dev list needs --analysis-only (test images are never training data)")
        name = a.name or os.path.splitext(os.path.basename(a.list))[0]
        pool = mc.Pool(mc.read_list(a.list), name, PLAN.workers)
        out = a.out or paths.TARGETS / "analysis_only" / f"t_{mc.cue_tag(cues)}_{name}.csv"
    print(f"{len(pool)} images, workers={PLAN.workers}")
    compute_targets(pool, cues, out, PLAN.workers, a.seed, a.samples, a.constraint)


if __name__ == "__main__":
    main()
