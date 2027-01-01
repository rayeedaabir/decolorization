"""E-score with the colour content fidelity ratio (CCFR) taken from neighbouring pixels (post hoc).

Our E draws one set of 4,000 random pairs per image and uses it for CCPR and for CCFR. Lu et al. (2014)
print CCPR and CCFR of seven conversions of seven of Cadik's images (Table 6, tau = 5). Random pairs reproduce
their CCPR, but not their CCFR; pairs of neighbouring pixels do. This script repeats two results with
CCFR from the pairs of horizontal and vertical neighbours, and leaves everything else as it was:

  1. published.csv        our values next to the printed ones (both kinds of pairs)
  2. observers.csv        agreement of E with Cadik's observers, tau 1..40 and single tau 4..9
  3. per_image.csv, table.csv, pairwise.csv   the three test sets, every method
  4. dev_table.csv        the main comparisons of the ablation study

    python src/near_pairs.py                # everything, about 5 minutes; writes results/NEAR
"""
import argparse, csv, glob, json, os, sys                              # noqa: E401
from pathlib import Path

import m2setup                                                         # noqa: F401  (pins the threads first)
import numpy as np

import m2common as mc
import paths
import stats_tools as stt
import evaluate_test as et
from fast_metrics import ContrastScorer

TAUS = range(1, 41)
PUB = {  # Lu et al. 2014, Table 6 (tau = 5): CIE Y, Grundland 2007, Rasche 2005, Smith 2008, Bala 2004, Neumann 2007, Gooch 2005
    "C8TZ7768": ([.743, .853, .916, .741, .769, .835, .822], [.998, .990, .965, .977, .452, .957, .994]),
    "tulips": ([.892, .875, .912, .899, .894, .872, .891], [.997, .986, .970, .960, .763, .978, .982]),
    "IM2-color": ([.364, .692, .681, .439, .522, .850, .875], [1, .999, .838, .993, .570, .997, 1]),
    "ramp": ([0, .813, .879, .110, .083, .879, .908], [1, 1, .373, 1, .433, .753, .908]),
    "balls0_color": ([.890, .910, .904, .891, .883, .860, .884], [.994, .978, .921, .913, .474, .973, .759]),
    "fruits": ([.842, .852, .886, .834, .813, .793, .815], [.995, .954, .894, .959, .657, .989, .861]),
    "ColorsPastel": ([.331, .752, .790, .333, .467, .814, .806], [1, .997, .722, .984, .638, .772, .982])}
ORDER = ["CIE Y", "Grundland 2007", "Rasche 2005", "Smith 2008", "Bala 2004", "Neumann 2007", "Gooch 2005"]


class NearScorer:
    """CCPR from the 4,000 random pairs of the main results, CCFR from all pairs of neighbours."""

    def __init__(self, rgb):
        from color import srgb_to_lab
        self.s = ContrastScorer(rgb)
        lab = srgb_to_lab(rgb)
        self.d = np.concatenate([np.linalg.norm(lab[:, 1:] - lab[:, :-1], axis=2).ravel(), np.linalg.norm(lab[1:] - lab[:-1], axis=2).ravel()])

    def curves(self, gray):
        g = np.clip(np.asarray(gray, float), 0, 1) * 100.0
        y = np.concatenate([np.abs(g[:, 1:] - g[:, :-1]).ravel(), np.abs(g[1:] - g[:-1]).ravel()])
        f1 = g.reshape(-1)
        x = np.abs(f1[self.s.i] - f1[self.s.j])
        P, Fr, Fn = [], [], []
        for t, om, has in zip(self.s.taus, self.s.omegas, self.s.has_omega):
            P.append((x[om] >= t).mean() if has else 0.0)
            a, b = x >= t, y >= t
            Fr.append(1 - (self.s.d_color[a] < t).mean() if a.any() else 1.0)
            Fn.append(1 - (self.d[b] < t).mean() if b.any() else 1.0)
        return np.array(P), np.array(Fr), np.array(Fn)


def harm(p, f):
    s = p + f
    return np.where(s > 0, 2 * p * f / np.where(s > 0, s, 1), 0.0)


def job(a):
    set_name, path, frozen, released = a
    from PIL import Image
    with Image.open(path) as im:
        rgb8 = np.asarray(im.convert("RGB"), np.uint8)
    grays, _ = et.make_grays(rgb8, frozen, released)
    s = NearScorer(rgb8 / 255.0)
    rows = []
    for m, g in grays.items():
        P, Fr, Fn = s.curves(g)
        e = harm(P, Fn)
        rows.append({"set": set_name, "image": os.path.basename(path), "method": m, "E": harm(P, Fr).mean(), "E_near": e.mean(), "CCPR": P.mean(), "CCFR": Fr.mean(), "CCFR_near": Fn.mean(),
                     "CCPR_t5": P[4], "CCFR_t5": Fr[4], "CCFR_near_t5": Fn[4], **{f"E_near_t{t}": e[t - 1] for t in range(4, 10)}})
    return rows


DEV = [("A2", "RGB + C, convex, Lu's energy (brief)", "RGB + C, not negative, 16"), ("A2", "RGB, convex, Lu's energy (brief)", "RGB, not negative, 16"),
       ("A2", "RGB + C, affine, Lu's energy (brief)", "RGB + C, any sign, 16"), ("A2", "RGB, affine, Lu's energy (brief)", "RGB, any sign, 16"),
       ("A3", "K = 96", "RGB + C, any sign, 96"), ("D23", "Lu's 66-point RGB grid + Lu's energy (brief's text)", "Lu et al., 66")]


def dev(out):
    """The main comparisons of the ablation (first seed, 417 held-out development images, 256 x 256 pixels)."""
    import pipeline
    pool = mc.dev_pool(1)
    where = {mc.norm_path(p): i for i, p in enumerate(pool.paths)}
    sc, rows = {}, []
    for study, arm, name in DEV:
        f = paths.results_dir(study)
        z = np.load(paths.ROOT / json.loads((f / "meta.json").read_text(encoding="utf-8"))["arms"][arm]["codebook"].replace("\\", "/"), allow_pickle=True)
        P, cues = np.asarray(z["protos"], float), tuple(str(c) for c in z["cues"])
        for r in csv.DictReader(open(f / "per_image.csv", encoding="utf-8")):
            if r["arm"] != arm or r["seed"] != "0":
                continue
            im = np.asarray(pool.imgs[where[mc.norm_path(r["image"])]])
            if r["image"] not in sc:
                sc[r["image"]] = NearScorer(im / 255.0)
                y = (im / 255.0) @ np.array([0.2126, 0.7152, 0.0722])
                p, fr, fn = sc[r["image"]].curves(y)
                rows.append({"arm": "BT.709", "image": r["image"], "E": harm(p, fr).mean(), "E_near": harm(p, fn).mean(), "CCFR_near": fn.mean()})
            p, fr, fn = sc[r["image"]].curves(pipeline.fuse(mc.cue_maps(im, cues), P[int(r["pred"])]))
            e = harm(p, fr).mean()
            assert abs(e - float(r["E"])) < 2e-6, (arm, r["image"], e, r["E"])
            rows.append({"arm": name, "image": r["image"], "E": e, "E_near": harm(p, fn).mean(), "CCFR_near": fn.mean()})
    mc.write_rows(out / "dev_per_image.csv", rows)
    dev_table(rows, out)


def dev_table(rows, out):
    V = {}
    for r in rows:
        V.setdefault(r["arm"], {})[r["image"]] = r
    ims = sorted(V["BT.709"])
    v = lambda a, k: np.array([float(V[a][i][k]) for i in ims])
    pairs = [("RGB + C, any sign, 16", "RGB + C, not negative, 16"), ("RGB, any sign, 16", "RGB, not negative, 16"), ("RGB + C, any sign, 16", "RGB, any sign, 16"), ("RGB + C, any sign, 96", "RGB + C, any sign, 16"),
             ("RGB + C, any sign, 96", "Lu et al., 66"), ("RGB + C, any sign, 96", "BT.709")]
    res = []
    for k in ("E", "E_near"):
        c = [stt.paired_compare(v(a, k), v(b, k)) for a, b in pairs]
        for (a, b), x, p in zip(pairs, c, stt.holm([x["p"] for x in c])):
            res.append({"measure": k, "a": a, "b": b, "images": len(ims), "mean_a": v(a, k).mean(), "mean_b": v(b, k).mean(), "wins_a": int((v(a, k) > v(b, k)).sum()), "wins_b": int((v(a, k) < v(b, k)).sum()), **{q: x[q] for q in ("mean_diff", "ci_lo", "ci_hi", "r", "p")}, "p_holm": float(p)})
    mc.write_rows(out / "dev_table.csv", res)
    mc.write_rows(out / "dev_means.csv", [{"arm": a, "images": len(ims), **{k: v(a, k).mean() for k in ("E", "E_near", "CCFR_near")}} for a in V])
    for r in res:
        print(r["measure"], r["a"], "-", r["b"], f"{r['mean_a']:.4f} {r['mean_b']:.4f} p {r['p_holm']:.2g} r {r['r']:.2f}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--out"); ap.add_argument("--only", choices=("test", "dev")); a = ap.parse_args()
    if a.only != "dev":
        test(a)
    if a.only != "test":
        o = Path(a.out) if a.out else paths.results_dir("NEAR"); o.mkdir(parents=True, exist_ok=True)
        dev(o)


def test(a):
    man = json.loads((paths.FROZEN / "manifest.json").read_text(encoding="utf-8"))
    frozen = [(et.PROPOSED, str(paths.ROOT / man["seeds"]["0"]["npz"])), (et.LITE, str(paths.ROOT / man["lite"]["deployed_file"]))]
    out = Path(a.out) if a.out else paths.results_dir("NEAR")
    out.mkdir(parents=True, exist_ok=True)
    rows, dup = [], {}
    for s in et.SETS:
        files = sorted(glob.glob(str(paths.ROOT / et.SETS[s] / "*.png")))
        dup[s] = et.duplicates(files)
        for r in mc.pmap(job, [(s, f, frozen, et.released_for(s, f)) for f in files], a.workers, s):
            rows += r
    finish(rows, dup, out)


def finish(rows, dup, out):
    mc.write_rows(out / "per_image.csv", rows)
    # the same random pairs as before: E must be the stored one
    old = {}
    for s in et.SETS:
        for r in csv.DictReader(open(paths.results_dir("TEST") / f"per_image_{s}.csv", encoding="utf-8")):
            old[s, r["image"], r["method"].replace(f"{et.PROPOSED} s0", et.PROPOSED)] = float(r["E"])
    print("largest change of E against the stored values:", max(abs(r["E"] - old[r["set"], r["image"], r["method"]]) for r in rows))
    V = {(r["set"], r["method"], r["image"]): r for r in rows}
    pub = []
    for im, (p, f) in PUB.items():
        for k, m in enumerate(ORDER):
            r = V["Cadik", m, im + ".png"]
            pub.append({"image": im, "method": m, "CCPR_printed": p[k], "CCPR_random": r["CCPR_t5"], "CCFR_printed": f[k], "CCFR_random": r["CCFR_t5"], "CCFR_near": r["CCFR_near_t5"]})
    mc.write_rows(out / "published.csv", pub)
    mc.write_rows(out / "published_summary.csv", [{"values": len(pub), **{f"mean_abs_diff_{k}": np.mean([abs(x[k] - x[k.split("_")[0] + "_printed"]) for x in pub]) for k in ("CCPR_random", "CCFR_random", "CCFR_near")}}])
    # observers
    from scipy.stats import kendalltau
    hum = {}
    for r in csv.DictReader(open(paths.results_dir("E4") / "human_scores.csv", encoding="utf-8")):
        hum.setdefault((r["experiment"], r["image"]), {})[r["method"]] = float(r["published_score"])
    ob = []
    for ex in ("ref-accuracy", "no_ref-preference"):
        ims = [i for e, i in hum if e == ex]
        for k in ["E", "E_near", "CCFR", "CCFR_near"] + [f"E_near_t{t}" for t in range(4, 10)]:
            t = np.array([kendalltau([hum[ex, i][m] for m in ORDER], [V["Cadik", m, i + ".png"][k] for m in ORDER])[0] for i in ims])
            t = np.nan_to_num(t)
            b = np.random.default_rng(0).choice(t, (10000, len(t))).mean(1)
            ob.append({"experiment": ex, "measure": k, "images": len(ims), "mean_tau": t.mean(), "ci_lo": np.percentile(b, 2.5), "ci_hi": np.percentile(b, 97.5), "p": stt.paired_compare(t, np.zeros(len(t)))["p"]})
    mc.write_rows(out / "observers.csv", ob)
    tab, pair = [], []
    for s in et.SETS:
        ims = sorted({r["image"] for r in rows if r["set"] == s}); uq = [i for i in ims if i not in dup[s]]
        me = [m for m in dict.fromkeys(r["method"] for r in rows if r["set"] == s)]
        vec = lambda m, k, am: np.array([V[s, m, i][k] if (s, m, i) in V else np.nan for i in am])
        for m in me:
            tab.append({"set": s, "method": m, "n": int(np.isfinite(vec(m, "E", ims)).sum()), **{k: np.nanmean(vec(m, k, ims)) for k in ("E", "E_near", "CCPR", "CCFR", "CCFR_near")}})
        tests = [dict(stt.paired_compare(vec(m, "E_near", uq), vec(et.PROPOSED, "E_near", uq)), set=s, method=m) for m in me if m != et.PROPOSED]
        for c, p in zip(tests, stt.holm([c["p"] for c in tests])):
            c["p_holm"] = float(p); pair.append(c)
    mc.write_rows(out / "table.csv", tab); mc.write_rows(out / "pairwise.csv", pair)
    for s in et.SETS:
        print(s)
        for t in sorted((t for t in tab if t["set"] == s), key=lambda t: -t["E_near"]):
            q = next((c for c in pair if c["set"] == s and c["method"] == t["method"]), {})
            print(f"  {t['method']:32s} E {t['E']:.4f}  E_near {t['E_near']:.4f}  CCFR {t['CCFR']:.3f}  CCFR_near {t['CCFR_near']:.3f}  p {q.get('p_holm', float('nan')):.2g} r {q.get('r', float('nan')):.2f}")


if __name__ == "__main__":
    main()
