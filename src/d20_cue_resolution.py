"""d20_cue_resolution.py -- D20: at what resolution must the chroma cue's statistics be
estimated?

The chroma cue needs two per-image statistics: the chroma axis (leading eigenvector of the
(a*, b*) covariance) and the range used to map the projection to [0, 1]. Both are global, so
they can be estimated on a small copy of the frame -- the selector's 128-px thumbnail already
exists -- and applied to every pixel of the full frame. This study measures what that costs in
quality and saves in time. Everything else is the deployed pipeline:

  arms   native (reference = what pipeline.py does) | statistics from a 256x256 copy |
         statistics from the 128x128 thumbnail (cv2 INTER_AREA, as pipeline.thumbnail)
  image  the native-resolution development image (decoded from its file, not the 256-px
         cache); projection and fusion at native resolution, chroma clipped to [0, 1]
  weights the prototype REF's selector chose for that image and seed (REF per_image.csv
         'pred'; REF's codebook of that seed) -- so only the chroma cue differs between arms
  rows   every (image, seed) that REF held out: 5 seeds, each image in the seeds in which it
         was held out
  metric E, CCPR, CCFR (tau 1-40, 4000 pairs), CCPR-iso (dL* <= 2) at native resolution;
         BT.709 E at native resolution for the gain column
  stats  per image (mean over its seeds): Wilcoxon vs native, Holm, rank-biserial r, 95 %
         bootstrap CI; per seed paired t with Holm (stats_tools, as ablate.py)
  extra  % of images whose chroma axis has the opposite sign to the native estimate (the
         cue is then inverted); % of chroma pixels outside [0, 1] before clipping; chroma-cue
         ms on the first 8 DIV2K development images at native resolution, one thread
         (median of 20 calls; includes the a*/b* conversion of the full frame)

    python src/d20_cue_resolution.py                 # after REF (reads REF's per-image rows)
Writes results/D20/: per_image.csv, seed_means.csv, table.csv, table.md, meta.json.

D20F (added after A2): A2's best arm selects with Lu's energy, which itself reads the
cue maps, so fixing the prototype (as D20 does for REF) would hide half the effect. --final
re-runs the selection for every chroma variant, on the same held-out rows of A2's best arm
(same codebooks), and adds the share of grey pixels clipped:
    python src/d20_cue_resolution.py --final         # after A2 -> results/D20F/
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import argparse                                   # noqa: E402
import csv                                        # noqa: E402
import json                                       # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import pipeline                                   # noqa: E402
import stats_tools as stt                         # noqa: E402

FINAL_ARM = "RGB + C, affine, K = 64, Lu's energy (brief)"     # A2's best arm
ARMS = (("Native resolution (reference: the deployed pipeline)", None),
        ("Statistics from a 256x256 copy", 256),
        ("Statistics from the 128x128 thumbnail", 128))
EPS = 1e-8


def _stats(a, b):
    """Mean of a*, b*, the chroma axis and the projection's min / range."""
    a = np.asarray(a, np.float64)
    b = np.asarray(b, np.float64)
    ma, mb = a.mean(), b.mean()
    da, db = a - ma, b - mb
    n1 = max(da.size - 1, 1)
    cov = np.array([[np.vdot(da, da) / n1 + EPS, np.vdot(da, db) / n1],
                    [np.vdot(da, db) / n1, np.vdot(db, db) / n1 + EPS]])
    axis = np.linalg.eigh(cov)[1][:, -1]
    proj = da * axis[0] + db * axis[1]
    return ma, mb, axis, float(proj.min()), float(np.ptp(proj))


def chroma_at(img8, size, ab_native=None):
    """Chroma cue of the full image with its statistics from `size` (None = the image itself).
    Returns (cue clipped to [0,1], axis, share of pixels outside [0,1] before clipping)."""
    a, b = ab_native if ab_native is not None else pipeline._ab(img8)
    ma, mb, axis, lo, rng = _stats(a, b) if size is None else _stats(*pipeline._ab(pipeline.thumbnail(img8, size)))
    c = ((a - ma) * axis[0] + (b - mb) * axis[1] - lo) / (rng + EPS)
    out = float(np.mean((c < 0) | (c > 1)))
    return np.clip(c, 0.0, 1.0), axis, out


def _job(args):
    path, items = args                          # items: [(seed, weights over R,G,B,CHROMA)]
    from PIL import Image
    from fast_metrics import ContrastScorer
    with Image.open(path) as im:
        img8 = np.asarray(im.convert("RGB"), np.uint8)
    rgb = img8.astype(np.float64) / 255.0
    full, iso = ContrastScorer(rgb), mc.IsoScorer(rgb, dL=2.0)
    ab = pipeline._ab(img8)
    cues = {}
    for name, size in ARMS:
        cues[name] = chroma_at(img8, size, ab)
    ax_native = cues[ARMS[0][0]][1]
    g709 = np.clip(rgb @ mc.bt709_weights(("R", "G", "B")), 0, 1)
    e709 = full.scores(g709)["E"]
    rows = []
    for seed, w in items:
        for name, _ in ARMS:
            c, ax, oor = cues[name]
            g = np.clip(rgb[..., 0] * w[0] + rgb[..., 1] * w[1] + rgb[..., 2] * w[2] + c * w[3], 0.0, 1.0)
            sc = full.scores(g)
            rows.append({"arm": name, "seed": seed, "E": sc["E"], "CCPR": sc["CCPR"], "CCFR": sc["CCFR"],
                         "CCPR_iso": iso.ccpr_iso(g), "E_bt709": e709, "chroma_out_of_range": oor,
                         "axis_flipped": int(np.dot(ax, ax_native) < 0), "chroma_weight": float(w[3]),
                         "H": img8.shape[0], "W": img8.shape[1]})
    return path, rows


def _job_final(args):
    """D20F: Lu's energy re-selects among the seed's codebook with each chroma variant, so the
    changed cue reaches both the selection and the fusion (A2's best arm and later)."""
    import lu_rt
    path, items = args                          # items: [(seed, protos (K x 4), clip, cap)]
    from PIL import Image
    from fast_metrics import ContrastScorer
    with Image.open(path) as im:
        img8 = np.asarray(im.convert("RGB"), np.uint8)
    rgb = img8.astype(np.float64) / 255.0
    full, iso = ContrastScorer(rgb), mc.IsoScorer(rgb, dL=2.0)
    ab = pipeline._ab(img8)
    cues = {name: chroma_at(img8, size, ab) for name, size in ARMS}
    ax_native = cues[ARMS[0][0]][1]
    g709 = np.clip(rgb @ mc.bt709_weights(("R", "G", "B")), 0, 1)
    e709 = full.scores(g709)["E"]
    rows = []
    for name, _ in ARMS:
        c, ax, oor = cues[name]
        stack = np.stack([rgb[..., 0], rgb[..., 1], rgb[..., 2], c])
        for seed, P, clip, cap in items:
            P = np.asarray(P, np.float64)
            k = lu_rt.select_from_cues(img8, stack, P, "brief", clip=clip, cap=cap)
            w = P[k]
            g = rgb[..., 0] * w[0] + rgb[..., 1] * w[1] + rgb[..., 2] * w[2] + c * w[3]
            out_oor = float(np.mean((g < 0) | (g > 1)))
            g = np.clip(g, 0.0, 1.0)
            sc = full.scores(g)
            rows.append({"arm": name, "seed": seed, "E": sc["E"], "CCPR": sc["CCPR"], "CCFR": sc["CCFR"],
                         "CCPR_iso": iso.ccpr_iso(g), "E_bt709": e709, "chroma_out_of_range": oor,
                         "axis_flipped": int(np.dot(ax, ax_native) < 0), "chroma_weight": float(w[3]),
                         "pred": int(k), "grey_out_of_range": out_oor, "H": img8.shape[0], "W": img8.shape[1]})
        del stack
    return path, rows


def _time_ms(img8, size, reps=20):
    import timeit
    f = (lambda: chroma_at(img8, size))
    f()
    return 1000 * float(np.median(timeit.repeat(f, number=1, repeat=reps)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref-study", default=None, help="study whose held-out rows are used (REF; with --final A2)")
    ap.add_argument("--ref-arm", default=None, help="arm of that study (default: its reference; with --final A2's best)")
    ap.add_argument("--final", action="store_true",
                    help="D20F: the arm selects with Lu's energy, re-run with each chroma variant (A2's best arm)")
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    import ablate
    final = a.final
    study = "D20F" if final else "D20"
    ref_study = a.ref_study or ("A2" if final else "REF")
    src = paths.RESULTS / ref_study
    meta_ref = json.loads((src / "meta.json").read_text(encoding="utf-8"))
    ref_arm = a.ref_arm or (FINAL_ARM if final and ref_study == "A2" else meta_ref["reference"])
    seeds = meta_ref["seeds"]
    with open(src / "per_image.csv", newline="", encoding="utf-8") as fh:
        prs = [r for r in csv.DictReader(fh) if r["arm"] == ref_arm]
    if not prs:
        raise SystemExit(f"no rows of {ref_arm!r} in {paths.rel(src / 'per_image.csv')}")
    ctx = ablate.Context(PLAN.workers)
    over = dict(ablate.STUDIES[ref_study][1]).get(ref_arm) if final else {}
    if over is None:
        raise SystemExit(f"arm {ref_arm!r} is not defined in study {ref_study} of ablate.py")
    cfg = dict(ablate.REF, **over)
    if tuple(mc.parse_cues(cfg["cues"])) != ("R", "G", "B", "CHROMA"):
        raise SystemExit("D20 is about the chroma cue: the arm's cue bank must be R,G,B,CHROMA")
    if final and cfg.get("virtual") not in ("lu_brief", "lu_brief_clip"):
        raise SystemExit("--final needs an arm that selects with Lu's energy (brief)")
    clip, cap = (cfg.get("virtual") == "lu_brief_clip", cfg.get("cap")) if final else (False, None)
    protos = {}
    for s in seeds:
        _, _, _, _, CB, f = ablate.get_codebook(ctx, cfg, s, "dev")
        protos[s] = np.asarray(CB["protos"], np.float64)
    by_img = {}
    for r in prs:
        s, k = int(r["seed"]), int(r["pred"])
        by_img.setdefault(r["image"], []).append((s, protos[s].tolist(), clip, cap) if final
                                                 else (s, protos[s][k].tolist()))
    jobs = [(str(mc.abspath(p)), items) for p, items in sorted(by_img.items())]
    out = paths.results_dir(study)
    t0 = time.perf_counter()
    rows = []
    name_of = {str(mc.abspath(p)): p for p in by_img}
    for path, rr in mc.pmap(_job_final if final else _job, jobs, PLAN.workers, f"{study} native scoring"):
        for r in rr:
            r["image"] = name_of[path]
            r["source"] = mc.source_of(r["image"])
            rows.append(r)
    mc.write_rows(out / "per_image.csv", rows)

    # timing: the first 8 DIV2K development images at native resolution (one thread)
    from PIL import Image
    div = [p for p in ctx.pool.paths if mc.source_of(p) == "DIV2K"][:8] or list(ctx.pool.paths)[:8]
    tms = {name: [] for name, _ in ARMS}
    mp = []
    for p in div:
        with Image.open(mc.abspath(p)) as im:
            img8 = np.asarray(im.convert("RGB"), np.uint8)
        mp.append(img8.shape[0] * img8.shape[1] / 1e6)
        for name, size in ARMS:
            tms[name].append(_time_ms(img8, size))

    names = [n for n, _ in ARMS]
    ref = names[0]
    imgs = sorted({r["image"] for r in rows})
    def per_img(name, key):
        d = {}
        for r in rows:
            if r["arm"] == name:
                d.setdefault(r["image"], []).append(r[key])
        return np.array([np.nanmean(d[i]) for i in imgs])
    def per_seed(name, key):
        return np.array([np.nanmean([r[key] for r in rows if r["arm"] == name and r["seed"] == s]) for s in seeds])
    seedm = [{"arm": n, "seed": s, **{k: float(np.nanmean([r[k] for r in rows if r["arm"] == n and r["seed"] == s]))
                                     for k in ("E", "CCPR", "CCFR", "CCPR_iso", "E_bt709")}}
             for n in names for s in seeds]
    mc.write_rows(out / "seed_means.csv", seedm)
    comps = {n: stt.paired_compare(per_img(n, "E"), per_img(ref, "E")) for n in names[1:]}
    seedc = {n: stt.seed_compare(per_seed(n, "E"), per_seed(ref, "E")) for n in names[1:]}
    ph = dict(zip(names[1:], stt.holm([comps[n]["p"] for n in names[1:]])))
    phs = dict(zip(names[1:], stt.holm([seedc[n]["p"] for n in names[1:]])))
    table = []
    for n in names:
        se = per_seed(n, "E")
        e709 = float(np.nanmean(per_img(n, "E_bt709")))
        e = float(np.nanmean(se))
        sub = [r for r in rows if r["arm"] == n]
        imgflip = {}
        for r in sub:
            imgflip[r["image"]] = r["axis_flipped"]
        row = {"arm": n, "E": e, "E_sd_seeds": float(np.std(se, ddof=1)) if len(se) > 1 else float("nan"),
               "CCPR": float(np.nanmean(per_seed(n, "CCPR"))), "CCFR": float(np.nanmean(per_seed(n, "CCFR"))),
               "CCPR_iso": float(np.nanmean(per_seed(n, "CCPR_iso"))), "E_bt709": e709,
               "gain_vs_bt709_pct": 100 * (e - e709) / e709,
               "axis_flipped_pct": 100 * float(np.mean(list(imgflip.values()))),
               "chroma_out_of_range_pct": 100 * float(np.mean([r["chroma_out_of_range"] for r in sub])),
               "chroma_ms_native": float(np.median(tms[n])), "n_images": len(imgs),
               "grey_out_of_range_pct": (100 * float(np.mean([r["grey_out_of_range"] for r in sub])) if final
                                         else float("nan"))}
        if n != ref:
            c = comps[n]
            row.update(dE=c["mean_diff"], ci_lo=c["ci_lo"], ci_hi=c["ci_hi"], p_img_holm=float(ph[n]), r=c["r"],
                       p_seed_holm=float(phs[n]))
        table.append(row)
    mc.write_rows(out / "table.csv", table)

    def f4(x):
        return "" if x is None or not np.isfinite(x) else f"{x:.4f}"
    how = (f"{ref_study}'s arm '{ref_arm}': Lu's energy re-selects among the seed's codebook with each chroma "
           f"variant, so the changed cue reaches selection and fusion" if final else
           "REF's chosen prototype per image and seed, so only the chroma cue differs")
    title = ("D20F -- Resolution of the chroma cue's statistics, with the selection re-run (A2's best arm)" if final
             else "D20 -- Resolution of the chroma cue's statistics")
    L = [f"# {title}", "",
         f"_d20_cue_resolution.py, {time.strftime('%d %b %Y %H:%M')}; {len(imgs)} development images at native "
         f"resolution ({len(rows) // len(names)} image-seed rows: the held-out rows of {ref_study}, seeds {seeds}); "
         f"{how}; E, CCPR, CCFR with tau 1-40 and 4000 pairs, "
         f"CCPR-iso dL* <= 2, at native resolution. Chroma ms: median of 20 calls, one thread, first {len(div)} DIV2K "
         f"development images ({np.mean(mp):.1f} MP on average)._", "",
         "| Arm | Realized E (native) | dE vs native [95 % CI] | CCPR | CCFR | CCPR-iso | BT.709 E | Gain vs BT.709 | "
         "Axis sign flipped (% images) | Chroma px outside [0,1] before clip (%) | Chroma-cue ms (native, 1 thread) | "
         + ("Grey px clipped (%) | " if final else "") + "p (image, Holm) | r | p (seed, Holm) |",
         "|" + "---|" * (15 if final else 14)]
    for t in table:
        nm = f"**{t['arm']}**" if t["arm"] == ref else t["arm"]
        dci = "—" if t["arm"] == ref else f"{t['dE']:+.4f} [{t['ci_lo']:.4f}, {t['ci_hi']:.4f}]"
        L.append(f"| {nm} | {f4(t['E'])} ± {f4(t['E_sd_seeds'])} | {dci} | {f4(t['CCPR'])} | {f4(t['CCFR'])} | "
                 f"{f4(t['CCPR_iso'])} | {f4(t['E_bt709'])} | {t['gain_vs_bt709_pct']:+.2f} % | {t['axis_flipped_pct']:.1f} | "
                 f"{t['chroma_out_of_range_pct']:.3f} | {t['chroma_ms_native']:.2f} | "
                 + (f"{t['grey_out_of_range_pct']:.3f} | " if final else "")
                 + ("— | — | — |" if t["arm"] == ref else
                    f"{stt.fmt_p(t['p_img_holm'])} | {t['r']:.3f} | {stt.fmt_p(t['p_seed_holm'])} |"))
    L += ["", "Native resolution means: UC Merced 256x256, AID 600x600, DIV2K about 2K wide (each image as stored). "
          "The 256 and 128 copies are square (cv2 INTER_AREA), like the selector's thumbnail.", ""]
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    mc.write_json(out / "meta.json", {"study": study, "title": title.split(" -- ", 1)[1],
                                      "seeds": seeds, "reference": ref, "ref_study": ref_study, "ref_arm": ref_arm,
                                      "selection": ({"rule": cfg.get("virtual"), "K": cfg["K"],
                                                     "constraint": cfg["constraint"], "cap": cap} if final else None),
                                      "n_images": len(imgs), "n_rows": len(rows),
                                      "timing_images": div, "timing_mp_mean": float(np.mean(mp)),
                                      "minutes": round((time.perf_counter() - t0) / 60, 1),
                                      "written": time.strftime("%Y-%m-%d %H:%M")})
    print("\n".join(L))
    print(f"== {study} done -> {paths.rel(out / 'table.md')}")


if __name__ == "__main__":
    main()
