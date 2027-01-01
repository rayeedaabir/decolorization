"""qualitative.py -- the example pictures, chosen by rules fixed before looking.

  gallery    all 299 test images x every method, with E: one sheet per image and index.html
             (sort and filter in the browser; local only, nothing is uploaded)
  section6   per test set, the images at the 90th, 50th and 10th percentile of
             E(method) - E(best method of other authors on that image), and the worst one
  ablations  development images held out in seed 0, same rule on E(arm B) - E(arm A), redrawn from
             the stored picks and codebooks without re-running anything. Each redrawn grey is scored
             again and must give the E in per_image.csv (the check is in ablation_picks.csv)
  failures   per test set, the three images where the method is furthest below BT.709
  brisque    why BRISQUE is worse: per test image, the length of the chosen weight vector |w| and the
             share of clipped pixels against BRISQUE(method) - BRISQUE(BT.709), Spearman correlation

THE RULE (written before any picture was made). "The method" is the deployed file
(seed 0). Images are sorted by the difference, ties by file name; percentile p takes position
round(p / 100 * (n - 1)). Pixel-identical copies (Color250) are left out. "Other authors" excludes
our RGB-only variant. No image is swapped afterwards.

    python src/qualitative.py                      # everything (after evaluate_test.py --nr)
    python src/qualitative.py --only section6 ablations
Writes results/QUAL/: gallery/, fig_*.png, *_picks.csv, brisque_*.csv, table.md.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)
else:
    PLAN = None

import argparse                                   # noqa: E402
import csv                                        # noqa: E402
import glob                                       # noqa: E402
import html                                       # noqa: E402
import json                                       # noqa: E402
import os                                         # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import evaluate_test as et                        # noqa: E402
import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
from fast_metrics import ContrastScorer           # noqa: E402

OURS = et.PROPOSED + " s0"
SHORT = {OURS: "Proposed", et.LITE: "Proposed, RGB only", "Lu RT (brief text)": "Lu RT (brief)", "GPEP/COPD 2026": "GPEP/COPD",
         **{f"DeColorful-Net (expert {x})": f"DeColorful-Net {x}" for x in "ABC"}}
ROW = {"90th percentile": "90th pct.", "10th percentile": "10th pct."}      # labels beside short rows
PCTS = ((90, "90th percentile"), (50, "median"), (10, "10th percentile"), (0, "worst"))
R_ = "(reference)"
# (key, study, [(arm name in the study, label under the picture)]); the difference is last arm - first arm
ABLATIONS = [
    ("weights", "D5", [(f"Simplex (convex) {R_}", "Convex weights"),
                       ("Affine (negative weights allowed, sum-to-one, clipped)", "Affine weights")]),
    ("selector", "A2", [("RGB + C, affine, learned ViT", "Learned ViT selects"),
                        ("RGB + C, affine, Lu's energy (brief)", "Lu's energy selects")]),
    ("codebook_size", "A3", [("K = 16", "K = 16"), ("K = 96", "K = 96")]),
    ("clipping_cap", "A3", [("Energy on the clipped grey, clipping cap 2 %", "Cap 2 %"),
                            ("Energy on the clipped grey, clipping cap 5 %", "Cap 5 %"),
                            ("Energy on the clipped grey, clipping cap 10 %", "Cap 10 %"),
                            ("Energy on the clipped grey (what is shown)", "No cap")]),
    ("cue_bank", "A3", [("RGB only (A2's twin)", "R, G, B"),
                        (f"RGB + C, affine, K = 64, Lu's energy (A2's best) {R_}", "R, G, B + chroma cue")]),
]


def short(m):
    return SHORT.get(m, m)


def read_csv(f):
    with open(f, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def choose(diff):
    """[(label, key)] by THE RULE. diff: {key: difference}."""
    order = sorted(diff, key=lambda k: (diff[k], str(k)))
    return [(lab, order[int(round(p / 100 * (len(order) - 1)))]) for p, lab in PCTS]


def frozen_two():
    man = json.loads((paths.FROZEN / "manifest.json").read_text(encoding="utf-8"))
    out = [(OURS, str(paths.ROOT / man["seeds"]["0"]["npz"]))]
    if man.get("lite"):
        out.append((et.LITE, str(paths.ROOT / man["lite"]["deployed_file"])))
    return out


class TestSet:
    """Scores of one test set (from evaluate_test.py's CSV) and its files."""

    def __init__(self, name):
        self.name = name
        self.files = {os.path.basename(f): f for f in sorted(glob.glob(str(paths.ROOT / et.SETS[name] / "*.png")))}
        self.rows = {}
        for r in read_csv(paths.RESULTS / "TEST" / f"per_image_{name}.csv"):
            if r["method"] == OURS or not r["method"].startswith(et.PROPOSED + " s"):
                self.rows.setdefault(r["image"], {})[r["method"]] = r
        dup = paths.RESULTS / "TEST" / f"duplicates_{name}.csv"
        self.dups = {r["image"] for r in read_csv(dup)} if dup.exists() else set()

    def E(self, img, m):
        return float(self.rows[img][m]["E"])

    def others(self, img):
        return {m: self.E(img, m) for m in self.rows[img] if m not in (OURS, et.LITE)}

    def best_other(self, img):
        o = self.others(img)
        return max(sorted(o), key=o.get)

    def margin(self):
        return {i: self.E(i, OURS) - max(self.others(i).values()) for i in self.rows if i not in self.dups}


def load_rgb(f):
    from PIL import Image
    with Image.open(f) as im:
        return np.asarray(im.convert("RGB"), np.uint8)


def grays_of(ts, img):
    g, _ = et.make_grays(load_rgb(ts.files[img]), frozen_two(), et.released_for(ts.name, ts.files[img]))
    return g


# ------------------------------------------------------------------------------------- gallery
def _font(size):
    from PIL import ImageFont
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def _sheet_job(args):
    path, frozen, released, scores, best, dst = args
    from PIL import Image, ImageDraw
    rgb = load_rgb(path)
    grays, _ = et.make_grays(rgb, frozen, released)
    order = [OURS] + ([et.LITE] if et.LITE in grays else []) + sorted((m for m in grays if m not in (OURS, et.LITE)),
                                                                     key=lambda m: -scores.get(m, -1))
    W = 300
    H = max(40, round(W * rgb.shape[0] / rgb.shape[1]))
    if H > 420:
        H, W = 420, max(120, round(420 * rgb.shape[1] / rgb.shape[0]))
    tiles = [("Input", None, Image.fromarray(rgb))] + [
        (short(m), scores.get(m), Image.fromarray(np.floor(np.clip(grays[m], 0, 1) * 255 + 0.5).astype(np.uint8)).convert("RGB")) for m in order]
    cw, ch, cols = max(W, 210) + 10, H + 40, min(6, max(2, 1500 // (max(W, 210) + 10)))
    n = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw + 10, n * ch + 10), "white")
    d, f = ImageDraw.Draw(sheet), _font(14)
    for k, (name, e, im) in enumerate(tiles):
        x, y = 10 + (k % cols) * cw, 8 + (k // cols) * ch
        sheet.paste(im.resize((W, H), Image.LANCZOS), (x, y))
        d.text((x, y + H + 1), name + ("  (best of the others)" if order[k - 1] == best and k else ""), fill="black", font=f)
        if e is not None:
            d.text((x, y + H + 17), f"E = {e:.3f}", fill=(40, 40, 40), font=f)
    sheet.save(dst, quality=90)
    return os.path.getsize(dst)


def gallery(sets, out, workers):
    g = paths.ensure(out / "gallery" / "sheets").parent
    jobs, items = [], []
    for ts in sets:
        for img in ts.rows:
            sc = {m: ts.E(img, m) for m in ts.rows[img]}
            best, name = ts.best_other(img), f"{ts.name}_{os.path.splitext(img)[0]}.jpg"
            jobs.append((ts.files[img], frozen_two(), et.released_for(ts.name, ts.files[img]), sc, best, str(g / "sheets" / name)))
            items.append({"set": ts.name, "image": img, "sheet": f"sheets/{name}", "ours": sc[OURS], "rgb_only": sc.get(et.LITE),
                          "best_other": best, "E_best_other": sc[best], "bt709": sc["BT.709"], "diff": sc[OURS] - sc[best]})
    size = sum(mc.pmap(_sheet_job, jobs, workers, "gallery", 2))
    mc.write_rows(g / "gallery.csv", items)
    cards = "\n".join(
        f'<figure data-set="{html.escape(i["set"])}" data-diff="{i["diff"]:.6f}" data-ours="{i["ours"]:.6f}" data-bt="{i["ours"] - i["bt709"]:.6f}">'
        f'<a href="{html.escape(i["sheet"])}"><img loading="lazy" src="{html.escape(i["sheet"])}" alt=""></a><figcaption><b>{html.escape(i["set"])} / {html.escape(i["image"])}</b> '
        f'proposed {i["ours"]:.3f} &middot; best other {i["E_best_other"]:.3f} ({html.escape(i["best_other"])}) &middot; difference {i["diff"]:+.3f} &middot; BT.709 {i["bt709"]:.3f}'
        f'</figcaption></figure>' for i in items)
    opts = "".join(f"<option>{html.escape(ts.name)}</option>" for ts in sets)
    (g / "index.html").write_text(f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Decolorization gallery</title>
<style>body{{font:15px/1.4 system-ui,sans-serif;margin:0 1.5rem 3rem;background:#fff;color:#111}}header{{position:sticky;top:0;background:#fff;padding:.8rem 0;border-bottom:1px solid #ccc}}
figure{{margin:1.2rem 0}}img{{max-width:100%;border:1px solid #ddd}}select{{font:inherit;margin-right:1rem}}</style>
<header><b>{len(items)} test images, every method</b> &nbsp; Set <select id="s"><option>all</option>{opts}</select>
Order <select id="o"><option value="f">file order</option><option value="diff">worst against the best other method first</option><option value="-diff">best against the best other method first</option>
<option value="bt">worst against BT.709 first</option><option value="ours">lowest E first</option></select></header><main id="m">
{cards}</main><script>
const m=document.getElementById('m'),all=[...m.children],s=document.getElementById('s'),o=document.getElementById('o');
function go(){{let v=all.filter(f=>s.value=='all'||f.dataset.set==s.value),k=o.value;
if(k!='f'){{const n=k[0]=='-',q=n?k.slice(1):k;v=[...v].sort((a,b)=>(a.dataset[q]-b.dataset[q])*(n?-1:1))}}m.replaceChildren(...v)}}
s.onchange=o.onchange=go;</script></html>""", encoding="utf-8")
    print(f"gallery: {len(items)} sheets, {size / 1e6:.0f} MB -> {paths.rel(g / 'index.html')}")
    return len(items)


# ------------------------------------------------------------------------------------- figures
def grid_figure(rows, f, width=7.2):
    """rows: [(row label, [(picture HxW or HxWx3, caption)])]. Text 7-8 pt at a full page width (183 mm)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "pdf.fonttype": 42})
    nc = max(len(r[1]) for r in rows)
    left, gap, cap = 0.24, 0.05, 0.30                                 # inches: row label, between pictures, caption
    w = (width - left - gap * (nc - 1)) / nc
    hs = [min(1.35 * w, max(w * p.shape[0] / p.shape[1] for p, _ in r[1])) for r in rows]
    H = sum(hs) + cap * len(rows) + 0.02
    fig = plt.figure(figsize=(width, H))
    y = H
    for (lab, pics), h in zip(rows, hs):
        y -= h
        fig.text(0.09 / width, (y + h / 2) / H, ROW.get(lab, lab), rotation=90, va="center", ha="center", fontsize=8)
        for k, (p, c) in enumerate(pics):
            ax = fig.add_axes([(left + k * (w + gap)) / width, y / H, w / width, h / H])
            ax.imshow(p, cmap="gray", vmin=0, vmax=1 if p.ndim == 2 else None, interpolation="lanczos")
            ax.set_xticks([])
            ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_visible(False)
            ax.set_anchor("S")
            fig.text((left + k * (w + gap) + w / 2) / width, (y - 0.03) / H, c, va="top", ha="center", fontsize=7, linespacing=1.05)
        y -= cap
    fig.savefig(f, dpi=400)
    plt.close(fig)


def comparison_row(ts, img, label):
    g, best = grays_of(ts, img), ts.best_other(img)
    fixed = ["BT.709", "Lu RT (brief text)"] + [m for m in ("GPEP/COPD 2026",) if m in g]
    cols = fixed + [best if best not in fixed else None, et.LITE, OURS]
    if cols[len(fixed)] is None:                       # the best other method already has a column: show the next best
        o = ts.others(img)
        cols[len(fixed)] = max(sorted(m for m in o if m not in fixed), key=o.get)
    cap = lambda m: f"{short(m)}{' *' if m == best else ''}\nE = {ts.E(img, m):.3f}"      # * = best method of other authors here
    return (label, [(load_rgb(ts.files[img]), "Input")] + [(np.clip(g[m], 0, 1), cap(m)) for m in cols if m in g])


def section6(sets, out):
    picks = []
    for ts in sets:
        d, rows = ts.margin(), []
        for lab, img in choose(d):
            rows.append(comparison_row(ts, img, lab))
            picks.append({"set": ts.name, "rule": lab, "image": img, "difference": d[img], "E_proposed": ts.E(img, OURS),
                          "best_other": ts.best_other(img), "E_best_other": max(ts.others(img).values()), "n_images": len(d)})
        grid_figure(rows, out / f"fig_section6_{ts.name}.png")
    mc.write_rows(out / "section6_picks.csv", picks)
    return picks


def failures(sets, out, n=3):
    picks = []
    for ts in sets:
        d = {i: ts.E(i, OURS) - ts.E(i, "BT.709") for i in ts.rows if i not in ts.dups}
        rows = []
        for img in sorted(d, key=lambda k: (d[k], k))[:n]:
            rows.append(comparison_row(ts, img, f"{d[img]:+.3f}"))
            picks.append({"set": ts.name, "image": img, "E_proposed": ts.E(img, OURS), "E_bt709": ts.E(img, "BT.709"),
                          "difference": d[img], "below_bt709": "yes" if d[img] < 0 else "no (the smallest gain)"})
        grid_figure(rows, out / f"fig_failures_{ts.name}.png")
    mc.write_rows(out / "failures_picks.csv", picks)
    return picks


def ablations(out):
    """Redraw stored picks of seed 0; every redrawn grey is scored again and compared with per_image.csv."""
    import pipeline
    pool = mc.dev_pool(1)
    where = {mc.norm_path(p): i for i, p in enumerate(pool.paths)}
    picks = []
    for key, study, arms in ABLATIONS:
        d = paths.RESULTS / study
        if not (d / "per_image.csv").exists():
            print(f"  {key}: {study} not found, skipped")
            continue
        meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))["arms"]
        rows = {a: {} for a, _ in arms}
        for r in read_csv(d / "per_image.csv"):
            if r["arm"] in rows and r["seed"] == "0":
                rows[r["arm"]][r["image"]] = r
        books = {}
        for a, _ in arms:
            f = paths.ROOT / meta[a]["codebook"]
            if "_s0_" not in f.name:
                raise SystemExit(f"{study} / {a}: expected the seed 0 codebook in meta.json, found {f.name}")
            z = np.load(f, allow_pickle=True)
            books[a] = (np.asarray(z["protos"], float), tuple(str(c) for c in z["cues"]))
        first, last = arms[0][0], arms[-1][0]
        diff = {i: float(rows[last][i]["E"]) - float(rows[first][i]["E"]) for i in rows[last] if i in rows[first]}
        fig = []
        for lab, img in choose(diff):
            u8 = np.asarray(pool.imgs[where[mc.norm_path(img)]])
            sc, pics = ContrastScorer(u8 / 255.0, **mc.FULL), [(u8, "Input")]
            for a, name in arms:
                P, cues = books[a]
                r = rows[a][img]
                g = pipeline.fuse(mc.cue_maps(u8, cues), P[int(r["pred"])])
                e = sc.E(g)
                picks.append({"figure": key, "study": study, "rule": lab, "image": img, "arm": a, "prototype": int(r["pred"]),
                              "E_in_csv": float(r["E"]), "E_redrawn": e, "same": "yes" if abs(e - float(r["E"])) < 2e-6 else "NO",
                              "difference_last_minus_first": diff[img], "n_images": len(diff)})
                pics.append((g, f"{name}\nE = {e:.3f}"))
            fig.append((lab, pics))
        grid_figure(fig, out / f"fig_ablation_{key}.png", 7.2 if len(arms) > 2 else 5.4)
    if picks:
        mc.write_rows(out / "ablation_picks.csv", picks)
        bad = [p for p in picks if p["same"] == "NO"]
        if bad:
            raise SystemExit(f"{len(bad)} redrawn ablation picture(s) do not give the stored E: see ablation_picks.csv")
    return picks


# ------------------------------------------------------------------------------------- BRISQUE
def _weight_job(args):
    path, npz = args
    import pipeline
    dec = pipeline.Decolorizer.load(npz)
    rgb = load_rgb(path)
    st = dec.cues(rgb)
    j = dec.select(rgb, st)
    raw = np.tensordot(dec.w[j], st, 1)
    w = dec.w[j]
    return j, float(np.linalg.norm(w)), float(np.linalg.norm(w[:3])), float(w[3]) if len(w) > 3 else 0.0, 100 * float(np.mean((raw < 0) | (raw > 1)))


def brisque(sets, out, workers):
    from scipy.stats import spearmanr
    import stats_tools as stt
    rows = []
    for ts in sets:
        imgs = [i for i in ts.rows if i not in ts.dups]
        if not imgs or ts.rows[imgs[0]][OURS].get("BRISQUE") in (None, ""):
            print("  BRISQUE diagnostic skipped: run evaluate_test.py --nr first")
            return []
        res = mc.pmap(_weight_job, [(ts.files[i], frozen_two()[0][1]) for i in imgs], workers, f"weights {ts.name}", 4)
        for i, (j, n, n3, wc, clip) in zip(imgs, res):
            a, b = float(ts.rows[i][OURS]["BRISQUE"]), float(ts.rows[i]["BT.709"]["BRISQUE"])
            rows.append({"set": ts.name, "image": i, "prototype": j, "w_norm": n, "w_norm_rgb": n3, "w_chroma": wc,
                         "clipped_pct": clip, "BRISQUE": a, "BRISQUE_bt709": b, "BRISQUE_penalty": a - b})
    mc.write_rows(out / "brisque_per_image.csv", rows)
    tab = []
    for s in [t.name for t in sets] + ["All"]:
        q = [r for r in rows if s in (r["set"], "All")]
        for key, lab in (("w_norm", "length of the weight vector |w|"), ("clipped_pct", "clipped pixels (%)")):
            c = spearmanr([r[key] for r in q], [r["BRISQUE_penalty"] for r in q])
            tab.append({"set": s, "n": len(q), "against": lab, "spearman_rho": float(c[0]), "p": float(c[1]),
                        "median_of_quantity": float(np.median([r[key] for r in q])), "median_penalty": float(np.median([r["BRISQUE_penalty"] for r in q]))})
    for t, p in zip(tab, stt.holm([t["p"] for t in tab])):
        t["p_holm"] = float(p)
    mc.write_rows(out / "brisque_correlation.csv", tab)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "font.sans-serif": ["Arial", "DejaVu Sans"], "axes.spines.top": False, "axes.spines.right": False})
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True, layout="constrained")
    sty = {"Color250": ("o", "#8A8A8A", 9), "Cadik": ("^", "#0072B2", 22), "Kodak-24": ("s", "#D55E00", 16)}
    for ax, key, lab in zip(axs, ("w_norm", "clipped_pct"), ("Length of the chosen weight vector |w|", "Clipped pixels (%)")):
        for s in [t.name for t in sets]:
            m, c, z = sty.get(s, ("o", "k", 10))
            q = [r for r in rows if r["set"] == s]
            ax.scatter([r[key] for r in q], [r["BRISQUE_penalty"] for r in q], marker=m, s=z, facecolors="none", edgecolors=c, linewidths=0.8, label=f"{s} (n = {len(q)})")
        ax.axhline(0, color="#6B6B6B", lw=0.7, zorder=0)
        ax.set_xlabel(lab)
        ax.margins(0.04)
    axs[0].set_ylabel("BRISQUE, proposed minus BT.709\n(above 0 = worse)")
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncols=3, frameon=False)
    fig.savefig(out / "fig_brisque.png", dpi=400)
    plt.close(fig)
    return tab


# ------------------------------------------------------------------------------------- report
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+", default=["gallery", "section6", "ablations", "failures", "brisque"])
    ap.add_argument("--sets", nargs="+", default=list(et.SETS))
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    out, W = paths.results_dir("QUAL"), PLAN.workers
    sets = [TestSet(s) for s in a.sets if (paths.RESULTS / "TEST" / f"per_image_{s}.csv").exists()]
    if "section6" in a.only:
        section6(sets, out)
    if "failures" in a.only:
        failures(sets, out)
    if "ablations" in a.only:
        ablations(out)
    if "brisque" in a.only:
        brisque(sets, out, W)
    if "gallery" in a.only:
        gallery(sets, out, W)
    report(out)


def report(out):
    """table.md from the CSVs in the folder (so a partial re-run keeps the other parts)."""
    get = lambda f: read_csv(out / f) if (out / f).exists() else []
    L = ["# QUAL -- Pictures: how each was chosen", "", f"_qualitative.py, {time.strftime('%d %b %Y %H:%M')}. The images were chosen by the rule in the script's "
         "header, written before any picture was made; seed 0 (the deployed file)._", ""]
    q = get("section6_picks.csv")
    if q:
        L += ["## Test-set figures", "", "In the pictures, * marks the best method of other authors on that image.", "", "| Set (images) | Rule | Image | E proposed | Best method of other authors | E | Difference |", "|---|---|---|---|---|---|---|"]
        L += [f"| {r['set']} ({r['n_images']}) | {r['rule']} | {r['image']} | {float(r['E_proposed']):.3f} | {r['best_other']} | {float(r['E_best_other']):.3f} | {float(r['difference']):+.3f} |" for r in q] + [""]
    q = get("failures_picks.csv")
    if q:
        L += ["## Failure cases", "", "The number beside each row of the picture is E(proposed) - E(BT.709).", "", "| Set | Image | E proposed | E BT.709 | Difference | Below BT.709 |", "|---|---|---|---|---|---|"]
        L += [f"| {r['set']} | {r['image']} | {float(r['E_proposed']):.3f} | {float(r['E_bt709']):.3f} | {float(r['difference']):+.3f} | {r['below_bt709']} |" for r in q] + [""]
    q = get("ablation_picks.csv")
    if q:
        L += ["## Ablation figures (development images, seed 0)", "", f"Redrawn from the stored picks: {sum(r['same'] == 'yes' for r in q)} of {len(q)} pictures give the stored E.", "",
              "| Figure | Rule | Image | Arm | E |", "|---|---|---|---|---|"]
        L += [f"| {r['figure']} ({r['study']}) | {r['rule']} | {os.path.basename(r['image'].replace(chr(92), '/'))} | {r['arm']} | {float(r['E_redrawn']):.3f} |" for r in q] + [""]
    q = get("brisque_correlation.csv")
    if q:
        import stats_tools as stt
        L += ["## Why BRISQUE is worse than BT.709's (diagnostic, post hoc)", "", "Spearman correlation with BRISQUE(proposed) - BRISQUE(BT.709); Holm over this table.", "",
              "| Set | n | Against | rho | p (Holm) | Median of the quantity | Median BRISQUE difference |", "|---|---|---|---|---|---|---|"]
        L += [f"| {r['set']} | {r['n']} | {r['against']} | {float(r['spearman_rho']):+.3f} | {stt.fmt_p(float(r['p_holm']))} | {float(r['median_of_quantity']):.3g} | {float(r['median_penalty']):+.2f} |" for r in q] + [""]
    n = len(get("gallery/gallery.csv"))
    if n:
        L += [f"Gallery of all {n} test images with every method: `QUAL/gallery/index.html` (open it in a browser).", ""]
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
