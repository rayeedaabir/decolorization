"""e4_human.py -- E4: do the contrast metrics agree with people?

Data: Cadik 2008, "Perceptual evaluation of color-to-grayscale image conversions" (Comput.
Graph. Forum 27(7)), the two archives from https://cadik.posvete.cz/color_to_gray_evaluation/
("Experimental data (csv)", "Experimental results (csv)"). 24 images, 7 conversions, two
paired-comparison experiments: accuracy (colour original shown) and preference (no reference).

1. Which published row is which image. The published score files name their rows image1..24
   only. The script recomputes every image's scores from the subjects' raw answers (Thurstone
   Case V) and matches them to the published rows. It stops unless every match is one-to-one,
   is the best match in its row and column, has r >= 0.99, and is the same in both experiments.
2. Metrics. Every released conversion (data/Cadik/<image>/, the same files evaluate_test.py reads) is
   scored against its original (data/Cadik_rgb/<image>.png) at native resolution with the same
   metric code as evaluate_test.py: E, CCPR, CCFR (tau 1-40), CCPR-iso (dL* <= 2), E over tau 1-15 and
   5-40, and with --nr NIQE and BRISQUE (pyiqa; lower is better, so their sign is flipped).
   An output whose size differs from its original is left out and counted.
3. Agreement, per experiment and metric: Kendall tau-b per image between the metric and the
   published human scores over the conversions; mean over the 24 images with a 95 % bootstrap CI;
   Spearman rho per image (mean); Wilcoxon signed-rank of the per-image tau against 0 with Holm
   correction within the experiment, separately for the main metrics (E, CCPR, CCPR-iso) and
   for the supplementary ones; share of images where the metric's best conversion is the people's best;
   tau-a pooled over every within-image pair. Reference line: tau between the two experiments.
Our method is not in this study (people never saw its outputs), so the model is not used.

    python src/e4_human.py                    # archives in data/Cadik_study/
    python src/e4_human.py --data <folder with the two zips> --nr

Writes results/E4/: mapping.csv, human_scores.csv, metric_scores.csv, per_image_tau.csv,
table.csv, table.md, meta.json.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import argparse                                   # noqa: E402
import csv                                        # noqa: E402
import hashlib                                    # noqa: E402
import io                                         # noqa: E402
import os                                         # noqa: E402
import time                                       # noqa: E402
import zipfile                                    # noqa: E402

import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import stats_tools as stt                         # noqa: E402
from fast_metrics import ContrastScorer           # noqa: E402

DATA_ZIP = "cadik08perceptualEvaluation-data.zip"
RESULTS_ZIP = "cadik08perceptualEvaluation-results.zip"
HUMAN = ["Color2Gray", "CIE Y", "Decolorize", "Bala04", "Neumann07", "Rasche05", "Smith08"]   # Cadik's column order
FILE_KEY = {"c2g_": "Color2Gray", "CIE_Y": "CIE Y", "Grundland07": "Decolorize", "Bala04": "Bala04",
            "Coloroid": "Neumann07", "rasche05": "Rasche05", "Smith08": "Smith08"}
LABEL = {"Color2Gray": "Gooch 2005", "CIE Y": "CIE Y", "Decolorize": "Grundland 2007", "Bala04": "Bala 2004",
         "Neumann07": "Neumann 2007", "Rasche05": "Rasche 2005", "Smith08": "Smith 2008"}   # = evaluate_test labels
EXPS = {"ref-accuracy": "Accuracy (colour original shown)", "no_ref-preference": "Preference (no reference)"}
METRICS = [("E", "E (tau 1-40)", 1), ("CCPR", "CCPR (tau 1-40)", 1), ("CCPR_iso", "CCPR-iso (dL* <= 2)", 1),
           ("CCFR", "CCFR (tau 1-40)", 1), ("E_t1_15", "E (tau 1-15)", 1), ("E_t5_40", "E (tau 5-40)", 1)]
PRIMARY = ("E", "CCPR", "CCPR_iso")               # the main metrics, fixed before the study; the rest are supplementary
NR_METRICS = [("NIQE", "NIQE (sign flipped)", -1), ("BRISQUE", "BRISQUE (sign flipped)", -1)]
MIN_R = 0.99


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def _method(header, where):
    hit = [v for k, v in FILE_KEY.items() if k.lower() in header.lower()]
    if len(hit) != 1:
        raise SystemExit(f"{where}: cannot tell which conversion column '{header}' is")
    return hit[0]


def read_raw(zip_path):
    """Win counts per (experiment, image): C[i, j] = answers where HUMAN[i] beat HUMAN[j]."""
    counts, n_files, incomplete, subjects = {}, {}, [], set()
    with zipfile.ZipFile(zip_path) as z:
        for n in sorted(z.namelist()):
            if not n.endswith("_pairs.csv"):
                continue
            exp, subject, fname = n.split("/")
            subjects.add((exp, subject))
            rows = list(csv.reader(io.TextIOWrapper(z.open(n), "latin-1")))
            hdr = rows[0][1:]
            if [r[0] for r in rows[1:]] != hdr:
                raise SystemExit(f"{n}: row and column labels differ")
            meth = [_method(h, n) for h in hdr]
            if sorted(meth) != sorted(HUMAN):
                raise SystemExit(f"{n}: expected the 7 conversions once each, found {meth}")
            M = np.array([[int(x) for x in r[1:]] for r in rows[1:]], float)
            idx = [meth.index(m) for m in HUMAN]
            M = M[np.ix_(idx, idx)]
            off = (M + M.T)[~np.eye(len(HUMAN), dtype=bool)]
            if np.any(off > 1) or np.trace(M) != 0:
                raise SystemExit(f"{n}: a pair is answered both ways or a conversion is compared with itself")
            missing = int((off == 0).sum() // 2)
            if missing:
                incomplete.append(f"{n} ({missing} of 21 pairs unanswered)")
            key = (exp, fname[:-len("_pairs.csv")])
            counts[key] = counts.get(key, 0) + M
            n_files[key] = n_files.get(key, 0) + 1
    return counts, n_files, incomplete, {e: sum(1 for x, _ in subjects if x == e) for e in EXPS}


def read_published(zip_path):
    out = {}
    with zipfile.ZipFile(zip_path) as z:
        for n in z.namelist():
            if not n.endswith(".csv"):
                continue
            rows = list(csv.reader(io.TextIOWrapper(z.open(n), "latin-1")))
            if rows[0][1:] != HUMAN:
                raise SystemExit(f"{n}: unexpected columns {rows[0]}")
            out[os.path.splitext(os.path.basename(n))[0]] = {r[0]: np.array([float(x) for x in r[1:]]) for r in rows[1:]}
    return out


def thurstone(c):
    """Thurstone Case V scale values from a win-count matrix (proportions clipped to [0.01, 0.99])."""
    from scipy.stats import norm
    n = c + c.T
    with np.errstate(invalid="ignore", divide="ignore"):
        p = np.where(n > 0, c / np.where(n > 0, n, 1), 0.5)
    p = np.clip(p, 0.01, 0.99)
    np.fill_diagonal(p, 0.5)
    return norm.ppf(p).mean(1)


def match_rows(counts, published):
    """{image name: 'imageK'} from the raw answers; stops unless the match is unambiguous."""
    from scipy.optimize import linear_sum_assignment
    maps, report = {}, []
    for exp in EXPS:
        imgs = sorted(k[1] for k in counts if k[0] == exp)
        rows = sorted(published[exp], key=lambda s: int(s.replace("image", "")))
        if len(imgs) != len(rows):
            raise SystemExit(f"{exp}: {len(imgs)} images in the raw data but {len(rows)} published rows")
        Z = np.array([thurstone(counts[(exp, im)]) for im in imgs])
        P = np.array([published[exp][r] for r in rows])
        corr = np.corrcoef(np.vstack([Z, P]))[:len(imgs), len(imgs):]
        a, b = linear_sum_assignment(-corr)
        for i, j in zip(a, b):
            ok = corr[i, j] >= MIN_R and corr[i, j] == corr[i].max() and corr[i, j] == corr[:, j].max()
            if not ok:
                raise SystemExit(f"{exp}: '{imgs[i]}' does not match a published row unambiguously "
                                 f"(best r = {corr[i, j]:.4f}); the image order cannot be established")
            report.append({"experiment": exp, "image": imgs[i], "published_row": rows[j], "r": float(corr[i, j]),
                           "next_best_r": float(np.sort(corr[i])[-2]), "slope": float(np.polyfit(Z[i], P[j], 1)[0])})
        maps[exp] = {imgs[i]: rows[j] for i, j in zip(a, b)}
    if len({tuple(sorted(m.items())) for m in maps.values()}) != 1:
        raise SystemExit("the two experiments give different image orders; stopping")
    return next(iter(maps.values())), report


def _score_job(args):
    name, orig, released = args
    from PIL import Image
    with Image.open(orig) as im:
        rgb = np.asarray(im.convert("RGB"), np.uint8) / 255.0
    full = ContrastScorer(rgb)
    s115, s540 = ContrastScorer(rgb, taus=range(1, 16)), ContrastScorer(rgb, taus=range(5, 41))
    iso = mc.IsoScorer(rgb, dL=2.0)
    rows, skipped = [], []
    for method, f in released.items():
        with Image.open(f) as im:
            g = np.asarray(im.convert("L"), np.float64) / 255.0
        if g.shape != rgb.shape[:2]:
            skipped.append(f"{name}/{method} ({g.shape[1]}x{g.shape[0]} vs {rgb.shape[1]}x{rgb.shape[0]})")
            continue
        sc = full.scores(g)
        rows.append({"image": name, "method": method, "E": sc["E"], "CCPR": sc["CCPR"], "CCFR": sc["CCFR"],
                     "CCPR_iso": iso.ccpr_iso(g), "E_t1_15": s115.E(g), "E_t5_40": s540.E(g), "_file": f})
    return rows, skipped


def add_nr(rows):
    import torch
    import pyiqa
    from PIL import Image
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    niqe, brisque = pyiqa.create_metric("niqe", device=dev), pyiqa.create_metric("brisque", device=dev)
    for r in rows:
        with Image.open(r["_file"]) as im:
            g = np.asarray(im.convert("L"), np.float64) / 255.0
        x = torch.from_numpy(g).float()[None, None].repeat(1, 3, 1, 1).to(dev)
        if min(g.shape) < 192:
            x = torch.nn.functional.interpolate(x, scale_factor=192 / min(g.shape), mode="bicubic").clamp(0, 1)
        with torch.no_grad():
            r["NIQE"], r["BRISQUE"] = float(niqe(x)), float(brisque(x))


def spearman(x, y):
    from scipy.stats import spearmanr
    r = float(spearmanr(x, y)[0])
    return r if np.isfinite(r) else float("nan")


def kendall_b(x, y):
    from scipy.stats import kendalltau
    t = float(kendalltau(x, y)[0])
    return t if np.isfinite(t) else float("nan")


def pooled_tau_a(pairs):
    """(concordant - discordant) / all within-image pairs, over every image."""
    s = n = 0
    for x, y in pairs:
        for i in range(len(x)):
            for j in range(i + 1, len(x)):
                s += np.sign(x[i] - x[j]) * np.sign(y[i] - y[j])
                n += 1
    return float(s / n) if n else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(paths.ROOT / "data" / "Cadik_study"),
                    help="folder holding the two archives from Cadik's page")
    ap.add_argument("--nr", action="store_true", help="also NIQE and BRISQUE (pyiqa)")
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    dz, rz = os.path.join(a.data, DATA_ZIP), os.path.join(a.data, RESULTS_ZIP)
    for f in (dz, rz):
        if not os.path.exists(f):
            raise SystemExit(f"{f} not found. Download 'Experimental data (csv)' and 'Experimental results (csv)' from "
                             f"https://cadik.posvete.cz/color_to_gray_evaluation/ and pass their folder with --data")
    out = paths.results_dir("E4")
    counts, n_files, incomplete, subjects = read_raw(dz)
    published = read_published(rz)
    if sorted(published) != sorted(EXPS):
        raise SystemExit(f"published files {sorted(published)}; expected {sorted(EXPS)}")
    mapping, report = match_rows(counts, published)
    mc.write_rows(out / "mapping.csv", report)
    images = sorted(mapping, key=lambda s: s.lower())
    print(f"E4: {len(images)} images matched to the published rows (lowest r = {min(r['r'] for r in report):.4f})")

    human = {}
    hrows = []
    for exp in EXPS:
        for im in images:
            z = published[exp][mapping[im]]
            rec = thurstone(counts[(exp, im)])
            for k, m in enumerate(HUMAN):
                human[(exp, im, LABEL[m])] = float(z[k])
                hrows.append({"experiment": exp, "image": im, "published_row": mapping[im], "method": LABEL[m],
                              "published_score": float(z[k]), "recomputed_case_v": float(rec[k]),
                              "answer_files": n_files[(exp, im)]})
    mc.write_rows(out / "human_scores.csv", hrows)

    import evaluate_test as et                     # same released-output lookup as evaluate_test.py
    jobs = []
    for im in images:
        orig = paths.ROOT / "data" / "Cadik_rgb" / f"{im}.png"
        if not orig.exists():
            raise SystemExit(f"{paths.rel(orig)} not found")
        rel = et.released_for("Cadik", str(orig))
        missing = sorted(set(LABEL.values()) - set(rel))
        if missing:
            raise SystemExit(f"data/Cadik/{im}/: no released output for {missing}")
        jobs.append((im, str(orig), {m: str(mc.abspath(f)) for m, f in rel.items()}))
    res = list(mc.pmap(_score_job, jobs, PLAN.workers, "E4 scoring"))
    rows = [r for rr, _ in res for r in rr]
    skipped = [s for _, ss in res for s in ss]
    metrics = list(METRICS)
    if a.nr:
        add_nr(rows)
        metrics += NR_METRICS
    mc.write_rows(out / "metric_scores.csv", [{k: v for k, v in r.items() if k != "_file"} for r in rows])
    val = {(r["image"], r["method"]): r for r in rows}

    table, per_img, md = [], [], [f"# E4 -- Agreement of the metrics with people (Cadik 2008)", ""]
    md.append(f"_e4_human.py, {time.strftime('%d %b %Y %H:%M')}; {len(images)} images x 7 conversions; published "
              f"paired-comparison scores ({subjects['ref-accuracy']} + {subjects['no_ref-preference']} subjects in the raw data); metrics at native resolution, same code as evaluate_test.py._")
    md.append("")
    for exp, title in EXPS.items():
        lines, pvals = [], []
        for key, name, sign in metrics:
            taus, rhos, pairs, top = [], [], [], []
            for im in images:
                ms = [m for m in LABEL.values() if (im, m) in val and np.isfinite(val[(im, m)].get(key, np.nan))]
                if len(ms) < 3:
                    continue
                x = np.array([sign * val[(im, m)][key] for m in ms])
                y = np.array([human[(exp, im, m)] for m in ms])
                t = kendall_b(x, y)
                taus.append(t)
                rhos.append(spearman(x, y))
                pairs.append((x, y))
                top.append(ms[int(np.argmax(x))] == ms[int(np.argmax(y))])
                per_img.append({"experiment": exp, "metric": key, "image": im, "n_methods": len(ms), "kendall_tau_b": t,
                                "spearman_rho": rhos[-1],
                                "metric_best": ms[int(np.argmax(x))], "people_best": ms[int(np.argmax(y))]})
            lo, hi = stt.bootstrap_ci(taus)
            p = stt.wilcoxon_p(taus)
            pvals.append(p)
            lines.append({"experiment": exp, "metric": key, "metric_name": name, "family": "plan" if key in PRIMARY else
                          "supplementary", "n_images": len(taus), "mean_rho": float(np.nanmean(rhos)) if rhos else float("nan"),
                          "mean_tau": float(np.nanmean(taus)) if taus else float("nan"), "ci_lo": lo, "ci_hi": hi, "p": p,
                          "top1_agree_pct": 100 * float(np.mean(top)) if top else float("nan"),
                          "pooled_tau_a": pooled_tau_a(pairs)})
        for fam in ("plan", "supplementary"):
            sel = [i for i, ln in enumerate(lines) if ln["family"] == fam]
            for i, ph in zip(sel, stt.holm([pvals[i] for i in sel])):
                lines[i]["p_holm"] = float(ph)
        table += lines
        md += [f"## {title}", "",
               "| Metric | Mean Kendall tau [95 % CI] | Mean Spearman rho | p (Holm) | Best conversion agrees (% of images) | Pooled tau-a | Images |",
               "|---|---|---|---|---|---|---|"]
        for fam in ("plan", "supplementary"):
            for ln in [x for x in lines if x["family"] == fam]:
                nm = ln["metric_name"] if fam == "plan" else f"{ln['metric_name']} (suppl.)"
                md.append(f"| {nm} | {ln['mean_tau']:.3f} [{ln['ci_lo']:.3f}, {ln['ci_hi']:.3f}] | {ln['mean_rho']:.3f} | "
                          f"{stt.fmt_p(ln['p_holm'])} | {ln['top1_agree_pct']:.1f} | {ln['pooled_tau_a']:.3f} | {ln['n_images']} |")
        md.append("")
        md.append("Holm correction within this experiment: over E, CCPR and CCPR-iso (the main metrics), and "
                  "separately over the supplementary rows.")
        md.append("")
    ref = [kendall_b([human[("ref-accuracy", im, m)] for m in LABEL.values()],
                     [human[("no_ref-preference", im, m)] for m in LABEL.values()]) for im in images]
    rlo, rhi = stt.bootstrap_ci(ref)
    md.append(f"Reference: Kendall tau between the two human experiments, mean over images "
              f"{np.mean(ref):.3f} [{rlo:.3f}, {rhi:.3f}].")
    md.append(f"Published rows matched to images from the raw answers: lowest r = {min(r['r'] for r in report):.4f}, "
              f"highest r of any other row = {max(r['next_best_r'] for r in report):.4f} (mapping.csv).")
    if incomplete:
        md.append(f"Incomplete answer files (kept; unanswered pairs add nothing): {'; '.join(incomplete)}.")
    if skipped:
        md.append(f"Left out because their size differs from the original: {'; '.join(skipped)}.")
    md.append("")
    mc.write_rows(out / "per_image_tau.csv", per_img)
    mc.write_rows(out / "table.csv", table)
    (out / "table.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    mc.write_json(out / "meta.json", {"written": time.strftime("%Y-%m-%d %H:%M"), "data_zip": dz, "data_sha256_16": _sha(dz),
                                      "results_zip": rz, "results_sha256_16": _sha(rz), "images": images,
                                      "answer_files": int(sum(n_files.values())), "subjects": subjects, "incomplete_files": incomplete,
                                      "skipped_outputs": skipped, "nr": a.nr, "min_match_r": MIN_R})
    print("\n".join(md))
    print(f"== E4 done -> {paths.rel(out / 'table.md')}")


if __name__ == "__main__":
    main()
