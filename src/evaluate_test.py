"""evaluate_test.py -- the frozen model on the three test sets.

The comparison with other methods and E1-E3 (robustness of the evaluation),
at NATIVE resolution, after freeze.py. Every test image is scored once per method; running
the script again recomputes identical numbers (it never trains or chooses anything).

Methods
  run by us   : Proposed (frozen; seed 0 = deployed, seeds 1-4 give the spread), the same method
                without the chroma cue ("Proposed, RGB only", seed 0; freeze.py --lite), BT.709,
                BT.709 + stretch, cv2decolor (Lu et al. 2012, OpenCV), Lu RT (code) and
                Lu RT (brief text) (Lu et al.'s real-time method, lu_rt.py)
  released    : Color250 -- Lu 2014, Lu 2012, CIE Y, Grundland 2007, Smith 2008, Gooch 2005
                Cadik     -- CIE Y, Grundland 2007, Bala 2004, Neumann 2007, Smith 2008,
                             Rasche 2005, Gooch 2005 (files inside data/Cadik/<image>/)
  Kodak-24 has no released outputs: run methods only.
  official code (added in Phase C): GPEP/COPD and DeColorful-Net (experts A, B, C), run
                by us with external_methods.py --export; their 8-bit pictures are read from
                external_outputs/. Without them the script gives Phase B's tables.
Phase B's folder is kept as results/TEST_phaseB, and every number of a method that was already there
is compared with it (unchanged.csv): the frozen method was scored once; adding rows for
other methods must not change it. The Holm-adjusted p values do change, because the family of tests
grows with the number of methods.
Metrics per image and method: E, CCPR, CCFR (tau 1-40), CCPR-iso (dL* <= 2), E over tau 1-15
and 5-40 (E1), CCPR-iso for dL* <= 0.5 / 1 / 3 / 5 and for BT.709-luma difference <= 2 (E2),
NIQE / BRISQUE with --nr (pyiqa). E3: for the dL* <= 2 pairs, the share BT.709 maps closer
than tau grey levels (method-independent), plus a histogram.
Statistics per set: Wilcoxon of every method vs Proposed on each metric (Holm within the
metric), rank-biserial r, 95 % bootstrap CI; Friedman + Nemenyi critical difference on E.
Pixel-identical images in a set (Color250 has 4 such pairs) count once in every statistical
test and in the CD ranks; the means in the tables use every image.

    python src/evaluate_test.py                    # all three sets
    python src/evaluate_test.py --sets Color250 --nr

Writes results/TEST/: per_image_<set>.csv, table_<set>.csv/.md, pairwise_<set>.csv,
cd_<set>.csv/.png, E1.csv/.md, E2.csv/.md, E3.csv/.md, E3_hist.csv/.png, scoring_record.json.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import argparse                                   # noqa: E402
import glob                                       # noqa: E402
import json                                       # noqa: E402
import os                                         # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import stats_tools as stt                         # noqa: E402
from fast_metrics import ContrastScorer           # noqa: E402

PROPOSED = "Proposed (frozen)"
LITE = "Proposed, RGB only (frozen)"          # freeze.py --lite: the frozen method without the chroma cue
EXTERNAL = {"GPEP/COPD 2026": "gpep_copd", "DeColorful-Net (expert A)": "dcn_a",
            "DeColorful-Net (expert B)": "dcn_b", "DeColorful-Net (expert C)": "dcn_c"}
RUN = ("BT.709", "BT.709 + stretch", "cv2decolor", "Lu RT (code)", "Lu RT (brief text)")
RUN_KEYS = {"BT.709": "bt709", "BT.709 + stretch": "bt709stretch", "cv2decolor": "cv2decolor",
            "Lu RT (code)": "lu_rt", "Lu RT (brief text)": "lu_rt_brief"}
# cv2decolor = OpenCV's Lu et al. 2012 (ICCP); Lu RT = their real-time variant, our
# reimplementation (lu_rt.py) in the circulating code's form and in the brief's text form.
COLOR250_RELEASED = {1: "Lu 2014", 2: "Lu 2012", 3: "CIE Y", 4: "Grundland 2007", 5: "Smith 2008", 6: "Gooch 2005"}
CADIK_RELEASED = (("CIE_Y", "CIE Y"), ("Grundland07", "Grundland 2007"), ("Bala04", "Bala 2004"),
                  ("Coloroid", "Neumann 2007"), ("Smith08", "Smith 2008"), ("rasche05", "Rasche 2005"),
                  ("c2g_", "Gooch 2005"))
SETS = {"Color250": "data/Color250_rgb", "Cadik": "data/Cadik_rgb", "Kodak-24": "data/Kodak"}
ISO_DL = (0.5, 1.0, 2.0, 3.0, 5.0)
E3_TAUS = (1, 5, 10, 20, 40)
METRICS = ["E", "CCPR", "CCFR", "CCPR_iso", "E_t1_15", "E_t5_40"] + \
          [f"CCPR_iso_dL{d:g}" for d in ISO_DL if d != 2.0] + ["CCPR_iso_Y709_2"]


def duplicates(files):
    """{image: earlier image with identical decoded pixels} (sorted file order; the first copy is kept)."""
    seen, dups = {}, {}
    for f in files:
        h = mc.pixel_hash_file(f)
        if h in seen:
            dups[os.path.basename(f)] = seen[h]
        else:
            seen[h] = os.path.basename(f)
    return dups


def released_for(set_name, orig_path):
    stem = os.path.splitext(os.path.basename(orig_path))[0]
    out = {}
    if set_name == "Color250":
        for k, name in COLOR250_RELEASED.items():
            f = paths.ROOT / "data" / "Color250" / "images" / f"{stem}_{k}.png"
            if f.exists():
                out[name] = str(f)
    elif set_name == "Cadik":
        folder = paths.ROOT / "data" / "Cadik" / stem
        files = glob.glob(str(folder / "*"))
        for key, name in CADIK_RELEASED:
            hit = [f for f in files if key.lower() in os.path.basename(f).lower()]
            if hit:
                out[name] = hit[0]
    for name, key in EXTERNAL.items():                     # other authors' official code, run by us
        f = paths.OUT / "external_outputs" / key / set_name / f"{stem}.png"
        if f.exists():
            out[name] = str(f)
    return out


def make_grays(rgb8, frozen, released):
    """({method: grey in [0, 1]}, [released outputs skipped for their size]) of one image."""
    from PIL import Image
    from decolorizers import get_any
    import pipeline
    grays = {}
    for name, npz in frozen:                       # [(name, npz)]: the seeds of Proposed, then the lite variant
        grays[name] = pipeline.Decolorizer.load(npz)(rgb8)
    for name in RUN:
        grays[name] = np.asarray(get_any(RUN_KEYS[name])(rgb8), float)
    skipped = []
    for name, f in released.items():
        with Image.open(f) as im:
            g = np.asarray(im.convert("L"), np.float64) / 255.0
        if g.shape != rgb8.shape[:2]:
            skipped.append(name)
            continue
        grays[name] = g
    return grays, skipped


def _job(args):
    set_name, path, frozen, released = args          # released: {method: file}, found by the parent
    from PIL import Image
    with Image.open(path) as im:
        rgb8 = np.asarray(im.convert("RGB"), np.uint8)
    rgb = rgb8 / 255.0
    full = ContrastScorer(rgb)
    s115, s540 = ContrastScorer(rgb, taus=range(1, 16)), ContrastScorer(rgb, taus=range(5, 41))
    isos = {d: mc.IsoScorer(rgb, dL=d) for d in ISO_DL}
    isoY = mc.IsoScorer(rgb, dL=2.0, lum="Y709")
    grays, skipped = make_grays(rgb8, frozen, released)
    rows = []
    for name, g in grays.items():
        sc = full.scores(g)
        r = {"set": set_name, "image": os.path.basename(path), "method": name, "E": sc["E"], "CCPR": sc["CCPR"],
             "CCFR": sc["CCFR"], "CCPR_iso": isos[2.0].ccpr_iso(g), "E_t1_15": s115.E(g), "E_t5_40": s540.E(g),
             "CCPR_iso_Y709_2": isoY.ccpr_iso(g)}
        for d in ISO_DL:
            if d != 2.0:
                r[f"CCPR_iso_dL{d:g}"] = isos[d].ccpr_iso(g)
        rows.append(r)
    # E3: what BT.709 does to near-iso-luminant pairs (method independent)
    iso2 = isos[2.0]
    dy = np.abs(iso2.y709[iso2.i] - iso2.y709[iso2.j])
    e3 = {"image": os.path.basename(path), "n_pairs": int(len(dy))}
    for t in E3_TAUS:
        e3[f"collapsed_below_{t}"] = float(np.mean(dy < t)) if len(dy) else float("nan")
    hist = np.histogram(dy, bins=np.arange(0, 41))[0]
    return rows, e3, hist, skipped


def summarise(set_name, rows, out, dups=None):
    """dups: {image: image it duplicates}; those images are left out of every test (not the means)."""
    dups = dups or {}
    methods = sorted({r["method"] for r in rows if not r["method"].startswith(PROPOSED)})
    seeds = sorted({r["method"] for r in rows if r["method"].startswith(PROPOSED)})
    imgs = sorted({r["image"] for r in rows})
    uniq = [i for i in imgs if i not in dups]
    val = {}
    for r in rows:
        val[(r["method"], r["image"])] = r
    def vec(m, key, among=None):
        among = imgs if among is None else among
        if m == PROPOSED:
            return np.array([val[(seeds[0], i)][key] for i in among])
        return np.array([val[(m, i)][key] if (m, i) in val else np.nan for i in among], float)
    def vtest(m, key):
        return vec(m, key, uniq)
    table, pair = [], []
    for m in [PROPOSED] + methods:
        t = {"method": m, "source": "run" if m in RUN or m in (PROPOSED, LITE) else "official code" if m in EXTERNAL else "released",
             "n_images": int(np.sum(np.isfinite(vec(m, "E"))))}
        for k in METRICS:
            t[k] = float(np.nanmean(vec(m, k)))
        if m == PROPOSED and len(seeds) > 1:
            sm = [np.nanmean([val[(s, i)]["E"] for i in imgs]) for s in seeds]
            t["E_sd_over_seeds"] = float(np.std(sm, ddof=1))
        table.append(t)
    for k in ("E", "CCPR", "CCFR", "CCPR_iso"):
        tests = []
        for m in methods:
            c = stt.paired_compare(vtest(m, k), vtest(PROPOSED, k))
            c.update(metric=k, method=m, n_images_tested=len(uniq))
            tests.append(c)
        for c, p in zip(tests, stt.holm([c["p"] for c in tests])):
            c["p_holm"] = float(p)
            pair.append(c)
    for t in table:
        for c in pair:
            if c["method"] == t["method"]:
                t[f"p_holm_{c['metric']}_vs_proposed"] = c["p_holm"]
                t[f"r_{c['metric']}"] = c["r"]
    full_methods = [m for m in [PROPOSED] + methods if np.all(np.isfinite(vtest(m, "E")))]
    fn = stt.friedman_nemenyi(np.column_stack([vtest(m, "E") for m in full_methods]), full_methods)
    mc.write_rows(out / f"table_{set_name}.csv", table)
    mc.write_rows(out / f"pairwise_{set_name}.csv", pair)
    mc.write_rows(out / f"cd_{set_name}.csv", [{"method": m, "avg_rank": r} for m, r in fn["avg_rank"].items()])
    cd_figure(fn, out / f"cd_{set_name}.png", set_name)
    nr = "NIQE" in METRICS
    L = [f"## Test sets -- {set_name} ({len(imgs)} images, native resolution)", "",
         "| Method | Source | E | CCPR | CCFR | CCPR-iso | p (Holm) E vs proposed | r | p (Holm) CCPR-iso | p (Holm) CCFR |"
         + (" NIQE | BRISQUE |" if nr else ""), "|---|---|---|---|---|---|---|---|---|---|" + ("---|---|" if nr else "")]
    for t in sorted(table, key=lambda t: -t["E"]):
        pe = "—" if t["method"] == PROPOSED else stt.fmt_p(t.get("p_holm_E_vs_proposed", np.nan))
        L.append(f"| {'**' + t['method'] + '**' if t['method'] == PROPOSED else t['method']} | {t['source']} | "
                 f"{t['E']:.4f}{' ± ' + format(t['E_sd_over_seeds'], '.4f') if 'E_sd_over_seeds' in t else ''} | "
                 f"{t['CCPR']:.4f} | {t['CCFR']:.4f} | {t['CCPR_iso']:.4f} | {pe} | "
                 f"{'—' if t['method'] == PROPOSED else format(t.get('r_E', np.nan), '.3f')} | "
                 f"{'—' if t['method'] == PROPOSED else stt.fmt_p(t.get('p_holm_CCPR_iso_vs_proposed', np.nan))} | "
                 f"{'—' if t['method'] == PROPOSED else stt.fmt_p(t.get('p_holm_CCFR_vs_proposed', np.nan))} |"
                 + (f" {t['NIQE']:.3f} | {t['BRISQUE']:.3f} |" if nr else ""))
    L += ["", f"Friedman on E ({fn['n']} images, {fn['k']} methods): chi2 = {fn['friedman_chi2']:.2f}, "
          f"p = {stt.fmt_p(fn['friedman_p'])}; Nemenyi CD (alpha 0.05) = {fn['cd']:.3f}. Average ranks: " +
          ", ".join(f"{m} {r:.2f}" for m, r in fn["avg_rank"].items()) + f". Figure: cd_{set_name}.png", ""]
    if dups:
        pairs_txt = ", ".join(f"{os.path.splitext(k)[0]} = {os.path.splitext(v)[0]}" for k, v in sorted(dups.items(), key=lambda kv: kv[1]))
        L += [f"Note: means are over all {len(imgs)} images; every statistical test (Wilcoxon + Holm, r, Friedman, "
              f"Nemenyi ranks, E1's p) uses the {len(uniq)} distinct images, because {len(dups)} image(s) are "
              f"pixel-identical to another image of the set ({pairs_txt}) and count once.", ""]
    return table, L, vtest, methods


def keep_phase_b():
    """Copy the folder of the first scoring (Phase B) to TEST_phaseB, once, before it is rewritten."""
    import shutil
    src, dst = paths.RESULTS / "TEST", paths.RESULTS / "TEST_phaseB"
    if (src / "TEST.md").exists() and not dst.exists():
        shutil.copytree(src, dst)
        print(f"kept Phase B's tables in {paths.rel(dst)}")


def method_sets(sets, out):
    """Which method has pictures on which set, and how many versions of it are shown (no set is treated differently)."""
    import csv
    n = {}
    for s in sets:
        with open(out / f"per_image_{s}.csv", newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                n.setdefault(r["method"], {}).setdefault(s, 0)
                n[r["method"]][s] += 1
    fam = {LITE: "Proposed", "Lu RT (code)": "Lu RT", "Lu RT (brief text)": "Lu RT", **{f"DeColorful-Net (expert {x})": "DeColorful-Net" for x in "ABC"}}
    rows = [{"method": m, "source": "official code, run by us" if m in EXTERNAL else "run by us" if m in RUN or m.startswith("Proposed") else "authors' released pictures",
             "version_of": fam.get(m, ""), **{s: n[m].get(s, 0) for s in sets}} for m in sorted(n) if not (m.startswith(PROPOSED + " s") and m != PROPOSED + " s0")]
    for r in rows:
        r["method"] = PROPOSED if r["method"] == PROPOSED + " s0" else r["method"]
    mc.write_rows(out / "method_sets.csv", rows)
    return ["", "## Which method has rows on which set", "", "Every method that we can run is run on every set, and every version of a method (two forms of Lu RT, three "
            "DeColorful-Net styles, two of ours) gets a row on every set. Released pictures exist only for the sets their authors chose, one picture per image and method.", "",
            "| Method | Source | Version of | " + " | ".join(f"{s} (images)" for s in sets) + " |", "|---|---|---|" + "---|" * len(sets)] + [
            f"| {r['method']} | {r['source']} | {r['version_of'] or '—'} | " + " | ".join(str(r[s]) if r[s] else "not released" for s in sets) + " |" for r in rows]


def unchanged(sets, out):
    """Compare every number of Phase B with the new files (6 significant digits, as they are stored)."""
    import csv
    rows = []
    for s in sets:
        old, new = paths.RESULTS / "TEST_phaseB" / f"per_image_{s}.csv", out / f"per_image_{s}.csv"
        if not old.exists():
            continue
        def read(f):
            with open(f, newline="", encoding="utf-8") as fh:
                return {(r["image"], r["method"]): r for r in csv.DictReader(fh)}
        A, B = read(old), read(new)
        for kind, keys, tol in (("contrast metrics", None, 2e-6), ("NIQE, BRISQUE", ("NIQE", "BRISQUE"), 1e-3)):
            n, worst, where = 0, 0.0, ""
            for k, ra in A.items():
                rb = B.get(k)
                for c, v in ra.items():
                    if c in ("set", "image", "method") or ((c in ("NIQE", "BRISQUE")) != (keys is not None)) or v == "":
                        continue
                    if rb is None or rb.get(c) in (None, ""):
                        if keys is None:
                            worst, where = float("inf"), f"{k[1]}, {k[0]}: missing"
                        continue
                    x, y = float(v), float(rb[c])
                    d = 0.0 if x == y or (x != x and y != y) else abs(x - y) / max(abs(x), 1e-9)
                    n += 1
                    if not d <= worst:
                        worst, where = d, f"{k[1]}, {k[0]}, {c}"
            if n or worst:
                rows.append({"set": s, "numbers": kind, "compared": n, "largest_relative_difference": worst,
                             "where": where, "unchanged": "yes" if worst <= tol else "NO"})
    if not rows:
        return []
    mc.write_rows(out / "unchanged.csv", rows)
    return ["", "## Check -- Phase B's numbers after adding methods", "",
            "Every per-image number of the first scoring (all methods scored then, the frozen method's five seeds included) against this run.", "",
            "| Set | Numbers | Compared | Largest relative difference | Unchanged |", "|---|---|---|---|---|"] + [
            f"| {r['set']} | {r['numbers']} | {r['compared']} | {r['largest_relative_difference']:.1e} | {r['unchanged']} |" for r in rows]


def cd_figure(fn, f, title):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        names, ranks = list(fn["avg_rank"]), list(fn["avg_rank"].values())
        fig, ax = plt.subplots(figsize=(6, 0.4 * len(names) + 1))
        ax.barh(range(len(names)), ranks, color="0.6")
        ax.errorbar(ranks, range(len(names)), xerr=fn["cd"] / 2, fmt="none", ecolor="k", capsize=3)
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names, fontsize=8)
        ax.invert_yaxis()
        ax.set_xlabel(f"Average rank on E (1 = best); bars = Nemenyi CD/2 = {fn['cd'] / 2:.2f}")
        ax.set_title(title, fontsize=9)
        fig.tight_layout()
        fig.savefig(f, dpi=200)
        plt.close(fig)
    except Exception as e:
        print(f"  (CD figure not drawn: {e})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", nargs="+", default=list(SETS))
    ap.add_argument("--nr", action="store_true", help="also NIQE and BRISQUE (pyiqa)")
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    keep_phase_b()
    man_f = paths.FROZEN / "manifest.json"
    if not man_f.exists():
        raise SystemExit("no frozen model -- run freeze.py first (freeze first, then score the test sets once)")
    man = json.loads(man_f.read_text(encoding="utf-8"))
    frozen = [(f"{PROPOSED} s{s}", str(paths.ROOT / man["seeds"][s]["npz"])) for s in sorted(man["seeds"], key=int)]
    if man.get("lite"):
        frozen.append((LITE, str(paths.ROOT / man["lite"]["deployed_file"])))
    out = paths.results_dir("TEST")
    rec_f = out / "scoring_record.json"
    rec = json.loads(rec_f.read_text(encoding="utf-8")) if rec_f.exists() else []
    rec.append({"when": time.strftime("%Y-%m-%d %H:%M"), "deployed_sha": man["deployed_sha"], "sets": a.sets,
                "official_code": sorted(k for k in EXTERNAL.values() if (paths.OUT / "external_outputs" / k).exists())})
    mc.write_json(rec_f, rec)
    md, e1, e2, e3_rows, hist_all = [f"# Test sets -- frozen model {man['deployed_sha']} (frozen {man['frozen_on']})", ""], [], [], [], {}
    for set_name in a.sets:
        files = sorted(glob.glob(str(paths.ROOT / SETS[set_name] / "*.png")))
        print(f"{set_name}: {len(files)} images")
        res = list(mc.pmap(_job, [(set_name, f, frozen, released_for(set_name, f)) for f in files], PLAN.workers, set_name))
        rows = [r for rr, _, _, _ in res for r in rr]
        if a.nr:
            add_nr(rows, set_name, files, frozen)
        mc.write_rows(out / f"per_image_{set_name}.csv", rows)
        skipped = sum(len(s) for _, _, _, s in res)
        dups = duplicates(files)
        if dups:
            mc.write_rows(out / f"duplicates_{set_name}.csv", [{"image": k, "identical_to": v} for k, v in sorted(dups.items())])
        table, L, vec, methods = summarise(set_name, rows, out, dups)
        if skipped:
            L.append(f"{skipped} released output(s) skipped because their size differs from the original.")
        md += L
        e3_rows += [dict(e, set=set_name) for _, e, _, _ in res]
        hist_all[set_name] = np.sum([h for _, _, h, _ in res], 0)
        others = [t for t in table if t["method"] != PROPOSED]
        for key, lab in (("E_t1_15", "{1..15}"), ("E", "{1..40} (reference)"), ("E_t5_40", "{5..40}")):
            order = sorted(table, key=lambda t: -t[key])
            best = max(others, key=lambda t: t[key])
            c = stt.paired_compare(vec(PROPOSED, key), vec(best["method"], key))
            rival = max((t for t in others if t["method"] != LITE), key=lambda t: t[key])
            cr = stt.paired_compare(vec(PROPOSED, key), vec(rival["method"], key))
            e1.append({"set": set_name, "tau_range": lab, "rank_of_proposed": 1 + [t["method"] for t in order].index(PROPOSED),
                       "n_methods": len(table), "E_proposed": next(t[key] for t in table if t["method"] == PROPOSED),
                       "best_baseline": best["method"], "E_best_baseline": best[key], "p": c["p"],
                       "best_other_authors": rival["method"], "E_best_other_authors": rival[key], "p_other_authors": cr["p"]})
        ref_order = [t["method"] for t in sorted(table, key=lambda t: -t["CCPR_iso"])]
        from scipy.stats import kendalltau
        for key, lab in [(f"CCPR_iso_dL{d:g}" if d != 2.0 else "CCPR_iso", f"dL* <= {d:g}" + (" (reference)" if d == 2.0 else ""))
                         for d in ISO_DL] + [("CCPR_iso_Y709_2", "d(BT.709 luma) <= 2")]:
            order = [t["method"] for t in sorted(table, key=lambda t: -t[key])]
            best = max(others, key=lambda t: t[key])
            rival = max((t for t in others if t["method"] != LITE), key=lambda t: t[key])
            e2.append({"set": set_name, "definition": lab, "CCPR_iso_proposed": next(t[key] for t in table if t["method"] == PROPOSED),
                       "best_baseline": best["method"], "CCPR_iso_best_baseline": best[key],
                       "best_other_authors": rival["method"], "CCPR_iso_best_other_authors": rival[key],
                       "rank_of_proposed": 1 + order.index(PROPOSED),
                       "kendall_tau_vs_reference": float(kendalltau([ref_order.index(m) for m in order], range(len(order)))[0])})
    for rows_, name in ((e1, "E1"), (e2, "E2")):
        ps = stt.holm([r["p"] for r in rows_]) if name == "E1" else None
        if ps is not None:
            for r, p in zip(rows_, ps):
                r["p_holm"] = float(p)
            for r, p in zip(rows_, stt.holm([r["p_other_authors"] for r in rows_])):
                r["p_holm_other_authors"] = float(p)
        mc.write_rows(out / f"{name}.csv", rows_)
    md += ["## E1 -- E-score threshold range", "", "| Set | tau range | Rank of proposed (of N) | E (proposed) | Best other row | E (best other row) | p (Holm) | Best method of other authors | E | p (Holm) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['set']} | {r['tau_range']} | {r['rank_of_proposed']} / {r['n_methods']} | {r['E_proposed']:.4f} | "
           f"{r['best_baseline']} | {r['E_best_baseline']:.4f} | {stt.fmt_p(r['p_holm'])} | "
           f"{r['best_other_authors']} | {r['E_best_other_authors']:.4f} | {stt.fmt_p(r['p_holm_other_authors'])} |" for r in e1]
    md += ["", "## E2 -- CCPR-iso definition sensitivity", "",
           "| Set | Definition | CCPR-iso (proposed) | Best other row | CCPR-iso (best other row) | Best method of other authors | CCPR-iso | Rank of proposed | Kendall tau vs reference ranking |",
           "|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['set']} | {r['definition']} | {r['CCPR_iso_proposed']:.4f} | {r['best_baseline']} | "
           f"{r['CCPR_iso_best_baseline']:.4f} | {r['best_other_authors']} | {r['CCPR_iso_best_other_authors']:.4f} | {r['rank_of_proposed']} | {r['kendall_tau_vs_reference']:.3f} |" for r in e2]
    md += method_sets(a.sets, out)
    mc.write_rows(out / "E3_per_image.csv", e3_rows)
    e3 = [{"set": s, **{f"collapsed_below_{t}": float(np.nanmean([r[f"collapsed_below_{t}"] for r in e3_rows if r["set"] == s]))
                        for t in E3_TAUS}} for s in a.sets]
    mc.write_rows(out / "E3.csv", e3)
    mc.write_rows(out / "E3_hist.csv", [{"set": s, "dY709_bin_start": b, "pairs": int(h[b])} for s, h in hist_all.items() for b in range(40)])
    md += ["", "## E3 -- What BT.709 does to dL* <= 2 pairs", "", "Mean over images of the share of near-iso-luminant pairs "
           "(dL* <= 2, 200 000 sampled per image) that BT.709 maps closer than tau grey levels (0-100 scale).", "",
           "| tau | " + " | ".join(a.sets) + " |", "|---|" + "---|" * len(a.sets)]
    md += [f"| {t} | " + " | ".join(f"{100 * next(r[f'collapsed_below_{t}'] for r in e3 if r['set'] == s):.1f} %" for s in a.sets) + " |"
           for t in E3_TAUS]
    e3_figure(hist_all, out / "E3_hist.png")
    md += ["", "Histogram data: E3_hist.csv; figure: E3_hist.png"]
    md += unchanged(a.sets, out)
    (out / "TEST.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


def e3_figure(hist_all, f):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(5, 3))
        for s, h in hist_all.items():
            ax.plot(np.arange(40) + 0.5, h / max(1, h.sum()), label=s)
        ax.set_xlabel("|difference in BT.709 grey level| (0-100) for pairs with dL* <= 2")
        ax.set_ylabel("share of pairs")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(f, dpi=200)
        plt.close(fig)
    except Exception as e:
        print(f"  (E3 figure not drawn: {e})")


def add_nr(rows, set_name, files, frozen):
    """NIQE / BRISQUE per image and method (pyiqa)."""
    import torch
    import pyiqa
    from PIL import Image
    from decolorizers import get_any
    import pipeline
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    niqe, brisque = pyiqa.create_metric("niqe", device=dev), pyiqa.create_metric("brisque", device=dev)
    by = {(r["image"], r["method"]): r for r in rows}
    decs = {name: pipeline.Decolorizer.load(npz) for name, npz in frozen}
    for f in files:
        with Image.open(f) as im:
            rgb8 = np.asarray(im.convert("RGB"), np.uint8)
        grays = {m: d(rgb8) for m, d in decs.items()}
        grays.update({m: np.asarray(get_any(RUN_KEYS[m])(rgb8), float) for m in RUN})
        for m, g2 in released_for(set_name, f).items():
            with Image.open(g2) as im:
                grays[m] = np.asarray(im.convert("L"), np.float64) / 255.0
        for m, g in grays.items():
            r = by.get((os.path.basename(f), m))
            if r is None or g.shape != rgb8.shape[:2]:
                continue
            x = torch.from_numpy(np.clip(g, 0, 1)).float()[None, None].repeat(1, 3, 1, 1).to(dev)
            if min(g.shape) < 192:
                x = torch.nn.functional.interpolate(x, scale_factor=192 / min(g.shape), mode="bicubic").clamp(0, 1)
            with torch.no_grad():
                r["NIQE"], r["BRISQUE"] = float(niqe(x)), float(brisque(x))
    METRICS.extend(["NIQE", "BRISQUE"])


if __name__ == "__main__":
    main()
