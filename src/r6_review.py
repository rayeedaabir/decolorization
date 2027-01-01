"""r6_review.py -- the rule for the choice of a variant, applied to every ablation table.

R6, fixed before the studies: choose the option with the best primary metric (realized E); if another
option is not significantly worse after Holm and is cheaper or simpler, choose that one.
ablate.py's tables test every arm against the *reference*; R6 needs every arm against the
*best* arm. This script reads each study's per_image.csv (nothing is re-run) and writes:

  per study   best arm by mean E (mean over seeds of the seed means, as in the tables);
              every other arm vs the best: mean and median per-image difference, Wilcoxon
              signed-rank on per-image E (mean over the seeds in which the image was held out)
              with Holm within the table, rank-biserial r, paired t on seed means with Holm;
              "eligible" = not significantly worse per image (p >= 0.05 after Holm, or r >= 0);
              cost columns from meta.json (parameters, selector ms, cue-bank ms, K).
Which eligible arm is "cheaper or simpler" is a judgement per table and not decided here.

    python src/r6_review.py
Writes results/R6/: table.csv, table.md.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import csv                                        # noqa: E402
import json                                       # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import stats_tools as stt                         # noqa: E402

ORDER = ["D1", "D2", "D3", "D4", "D5", "D7", "D8", "D9", "D10", "D11", "D12", "D13", "D14", "D15", "D16",
         "D17", "D18", "D21q", "D23", "A2", "A3"]
NOT_CANDIDATE = ("Cost reference", "Reference point", "Exhaustive scoring", "BT.709 (fixed)")


def load(study):
    d = paths.RESULTS / study
    if not (d / "per_image.csv").exists() or not (d / "meta.json").exists():
        return None
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    with open(d / "per_image.csv", newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return meta, rows


def review(study, meta, rows):
    arms = [a for a in meta["arms"] if any(r["arm"] == a for r in rows)]
    seeds = sorted({int(r["seed"]) for r in rows})
    img = {}
    seedv = {}
    for r in rows:
        e = float(r["E"])
        img.setdefault(r["arm"], {}).setdefault(r["image"], []).append(e)
        seedv.setdefault(r["arm"], {}).setdefault(int(r["seed"]), []).append(e)
    seedm = {a: np.array([np.mean(seedv[a][s]) for s in seeds]) for a in arms}
    meanE = {a: float(seedm[a].mean()) for a in arms}
    cand = [a for a in arms if not any(a.startswith(x) or x in a for x in NOT_CANDIDATE)]
    best = max(cand or arms, key=lambda a: meanE[a])      # best *candidate*; reference/cost rows are compared to it
    imgs = sorted(img[best])
    vec = {a: np.array([np.mean(img[a][i]) if i in img[a] else np.nan for i in imgs]) for a in arms}
    others = [a for a in arms if a != best]
    comp = {a: stt.paired_compare(vec[a], vec[best]) for a in others}
    sc = {a: stt.seed_compare(seedm[a], seedm[best]) for a in others}
    ph = dict(zip(others, stt.holm([comp[a]["p"] for a in others])))
    phs = dict(zip(others, stt.holm([sc[a]["p"] for a in others])))
    out = []
    for a in arms:
        m = meta["arms"].get(a) or {}
        d = vec[a] - vec[best]
        row = {"study": study, "arm": a, "reference": a == meta["reference"], "best": a == best,
               "candidate": not any(a.startswith(x) or x in a for x in NOT_CANDIDATE),
               "mean_E": meanE[a], "dE_vs_best": float(np.nanmean(d)), "median_dE_vs_best": float(np.nanmedian(d)),
               "p_image_holm": float(ph[a]) if a != best else float("nan"),
               "r": float(comp[a]["r"]) if a != best else float("nan"),
               "p_seed_holm": float(phs[a]) if a != best else float("nan"),
               "params": m.get("params"), "selector_ms": m.get("selector_cpu_ms"), "cue_ms": m.get("cue_ms"),
               "K": m.get("K")}
        row["eligible"] = (bool(a == best or not (row["p_image_holm"] < 0.05 and row["r"] < 0))
                           if row["candidate"] else None)
        out.append(row)
    return out


def main():
    allrows, L = [], ["# R6 -- every arm against its table's best arm", "",
                      f"_r6_review.py, {time.strftime('%d %b %Y %H:%M')}. Per-image E (mean over the seeds in which "
                      f"the image was held out): Wilcoxon signed-rank vs the best arm, Holm within the table, "
                      f"rank-biserial r; seed means: paired t, Holm. 'Best' = the best candidate arm; rows marked 'not a "
                      f"candidate' (reference points, cost references, BT.709) are compared with it but cannot be chosen "
                      f"(a positive dE there means that row beats our best candidate). Eligible = not significantly "
                      f"worse than the best per image. Which eligible arm is "
                      f"cheaper or simpler is a judgement per table and is not decided here._", ""]
    for st in ORDER:
        got = load(st)
        if not got:
            continue
        meta, rows = got
        rr = review(st, meta, rows)
        allrows += rr
        L += [f"## {st} -- {meta.get('title', '')}", "",
              "| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in sorted(rr, key=lambda x: -x["mean_E"]):
            name = r["arm"] + (" **[best]**" if r["best"] else "") + ("" if r["candidate"] else " (not a candidate)")
            f = lambda x, n=3: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.{n}f}" if isinstance(x, float) else str(x))
            L.append(f"| {name} | {r['mean_E']:.4f} | {r['dE_vs_best']:+.4f} / {r['median_dE_vs_best']:+.4f} | "
                     f"{'—' if r['best'] else stt.fmt_p(r['p_image_holm'])} | {'—' if r['best'] else f(r['r'])} | "
                     f"{'—' if r['best'] else stt.fmt_p(r['p_seed_holm'])} | {'—' if r['eligible'] is None else ('yes' if r['eligible'] else 'no')} | "
                     f"{f(r['params'], 0)} | {f(r['selector_ms'])} | {f(r['cue_ms'], 2)} | {f(r['K'], 0)} |")
        L.append("")
    out = paths.results_dir("R6")
    mc.write_rows(out / "table.csv", allrows)
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"== R6 review done -> {paths.rel(out / 'table.md')}")


if __name__ == "__main__":
    main()
