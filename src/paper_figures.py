"""paper_figures.py -- draws the nine figures of the article (and S4, S13, S14) from the result files.

No picture is made by a generative model: photos, test images, snapshots of the demo and CSV files go in, PNG files come out.

    python src/paper_figures.py                 # all nine figures
    python src/paper_figures.py --only 1 2 8    # only these
    python src/paper_figures.py --only S13      # Fig. S13 of the supplement (also: S1, S2, S4)
    python src/paper_figures.py --only S14      # Fig. S14: all 96 weightings applied to the picture of Fig. 3
    python src/paper_figures.py --out some_folder

Figures are written to figures/redrawn/. Needed: the image sets of data/README.md, and for Fig. 8 and S13 the
pictures in assets/demo_frames/ (they are in the repository).

==================== WHAT YOU CAN CHANGE: the block "INPUTS" below ====================
  Fig. 1   FIG1_IMAGE     a Color250 file name
  Fig. 2   FIG2_COLOUR    Color250 file names for part (a); part (b) follows the fixed percentile rule
  Fig. 3   FIG3_IMAGE     any picture (Kodak file name or a full path)
  Fig. 8   three ways, in this order:
             1. PNG files in  figures/redrawn/fig8 inputs/ :
                  pc_on.png  laptop_on.png  pi5_on.png        lights on
                  pc_off.png laptop_off.png pi5_off.png       lights off
                Each file is ONLY the colour camera picture (crop it from the screengrab, without the grey
                pictures and without the text). cv2decolor and the proposed grey are computed from it here.
             2. otherwise the saved snapshot named in FIG8_ON / FIG8_OFF (assets/demo_frames/)
             3. FIG8_PHOTOS: the two photos at the top
  Fig. S13 six PNG files in  figures/redrawn/figS13 inputs/ , made in the same way as for Fig. 8:
                  pc_1.png laptop_1.png pi5_1.png   (left half)     pc_2.png laptop_2.png pi5_2.png   (right half)
                Without them, the saved snapshots FIGS13_SNAPS are used. The two titles are FIGS13_TITLES below.
Figs. S3 and S5 to S12 are drawn by qualitative.py (results\\QUAL\\fig_*.png).
The E values under the pictures are read from results/TEST/per_image_*.csv, never typed.
"""
import argparse
import csv
import glob
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv, sys.argv = sys.argv, [sys.argv[0]]
import cv2                                                       # noqa: E402
import numpy as np                                               # noqa: E402
from PIL import Image, ImageOps                                  # noqa: E402
import qualitative as q                                          # noqa: E402
sys.argv = _argv

# ============================================================ INPUTS
FIG1_IMAGE = "79.png"
FIG2_COLOUR = ["154.png", "114.png", "219.png", "193.png"]       # the first one is the blue image
FIG3_IMAGE = "kodim23.png"
ROOT = HERE.parent
SNAPS = ROOT / "assets" / "demo_frames"
FIG8_ON = {"pc": "20261228_045405_173", "laptop": "20261228_055417_769", "pi5": "20261229_021336_816"}
FIG8_OFF = {"pc": "20261228_034904_519", "laptop": "20261228_055559_800", "pi5": "20261229_021929_020"}
PHOTOS = ROOT / "assets" / "demo_frames"
FIG8_PHOTOS = [("(a) Raspberry Pi 5 with its cooler", PHOTOS / "Raspberry Pi 5.jpg", (0.02, 0.98, 0.10, 0.90)),
               ("(b) Test place", PHOTOS / "Setup (front).jpg", (0.04, 0.96, 0.10, 0.88))]     # left, right, top, bottom of the crop
FIGS13_TITLES = ("(a) Blue object, lights on", "(b) Lights off, flashlight from the front")
FIGS13_SNAPS = ({"pc": "20261228_045408_595", "laptop": "20261228_055425_432", "pi5": "20261229_021354_584"},      # used when figS13 inputs has no picture
                {"pc": "20261228_045514_280", "laptop": "20261228_055610_983", "pi5": "20261229_021853_512"})
# ===================================================================

RED, DARK = "#C8102E", "#444444"
MM = 1 / 25.4
FULL, COL = 174 * MM, 84 * MM                                    # width of the page and of one column, inches
R = ROOT / "results"


def style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 8,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7, "savefig.dpi": 400})
    return plt


def rows_of(f):
    with open(f, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def pic(fig, a, box, **kw):
    """Picture in a box (left, bottom, width, height in inches)."""
    W, H = fig.get_size_inches()
    ax = fig.add_axes([box[0] / W, box[1] / H, box[2] / W, box[3] / H])
    ax.imshow(a, cmap="gray", vmin=0, vmax=1 if a.ndim == 2 and a.dtype.kind == "f" else None, interpolation="lanczos", aspect="auto", **kw)
    ax.set_axis_off()
    return ax


def text(fig, x, y, s, **kw):
    W, H = fig.get_size_inches()
    return fig.text(x / W, y / H, s, **kw)


# ============================================================ Fig. 1
def fig1(out):
    plt = style()
    ts = q.TestSet("Color250")
    g = q.grays_of(ts, FIG1_IMAGE)
    rgb = q.load_rgb(ts.files[FIG1_IMAGE])
    e = lambda m: ts.E(FIG1_IMAGE, m)
    tiles = [("(a) Input", None, rgb), ("(b) BT.709", "BT.709", None), ("(c) Lu et al., real-time", "Lu RT (brief text)", None), ("(d) Proposed", q.OURS, None)]
    gap, cap = 0.05, 0.19
    w = (COL - gap) / 2
    h = w * rgb.shape[0] / rgb.shape[1]
    fig = plt.figure(figsize=(COL, 2 * (h + cap)))
    for k, (name, m, a) in enumerate(tiles):
        x, y = (k % 2) * (w + gap), (1 - k // 2) * (h + cap)
        pic(fig, a if m is None else np.clip(g[m], 0, 1), (x, y, w, h))
        text(fig, x, y + h + 0.045, name, fontsize=8)
        if m:
            text(fig, x + w, y + h + 0.045, f"E = {e(m):.3f}", fontsize=8, ha="right", fontweight="bold" if m == q.OURS else "normal")
    fig.savefig(out / "Fig1_teaser.png")
    plt.close(fig)
    print("  Fig. 1:", FIG1_IMAGE, " ".join(f"{m} {e(m):.4f}" for m in ("BT.709", "Lu RT (brief text)", q.OURS)))


# ============================================================ Fig. 2
F2 = [("Input", None), ("BT.709", "BT.709"), ("cv2decolor", "cv2decolor"), ("Lu RT (brief)", "Lu RT (brief text)"), ("GPEP/COPD", "GPEP/COPD 2026"),
      ("RGB-only variant", q.et.LITE), ("Proposed", q.OURS)]


def fig2(out):
    plt = style()
    ts = q.TestSet("Color250")
    d = ts.margin()
    rule = [(lab, img) for lab, img in q.choose(d) if lab != "worst"]
    rows = [("a", None, i) for i in FIG2_COLOUR] + [("b", lab, i) for lab, i in rule]
    left, gap, cap, head, mid = 0.30, 0.045, 0.155, 0.17, 0.10
    n = len(F2)
    w = (FULL - left - gap * (n - 1)) / n
    data = []
    for part, lab, img in rows:
        rgb = q.load_rgb(ts.files[img])
        data.append((part, lab, img, rgb, q.grays_of(ts, img)))
    hs = [w * min(0.80, r[3].shape[0] / r[3].shape[1]) for r in data]
    H = head + sum(hs) + cap * len(hs) + mid
    fig = plt.figure(figsize=(FULL, H))
    for k, (name, _) in enumerate(F2):
        text(fig, left + k * (w + gap) + w / 2, H - 0.12, name, ha="center", fontsize=7.6, fontweight="bold" if name == "Proposed" else "normal")
    y, span = H - head, {"a": [], "b": []}
    for i, (part, lab, img, rgb, g) in enumerate(data):
        if part == "b" and data[i - 1][0] == "a":
            y -= mid
        h = hs[i]
        y -= h
        E = {m: ts.E(img, m) for _, m in F2 if m}
        top = max(round(v, 3) for v in E.values())
        for k, (_, m) in enumerate(F2):
            a = rgb if m is None else np.clip(g[m], 0, 1)
            hh, ww = a.shape[:2]
            if hh / ww > 0.80:                                        # tall pictures: keep the middle part
                c = int(round(0.80 * ww)); s = (hh - c) // 2; a = a[s:s + c]
            x = left + k * (w + gap)
            pic(fig, a, (x, y, w, h))
            if m:
                b = round(E[m], 3) == top
                text(fig, x + w / 2, y - 0.105, f"{E[m]:.3f}", ha="center", fontsize=7.2, fontweight="bold" if b else "normal")
            else:
                text(fig, x + w / 2, y - 0.105, "E:", ha="center", fontsize=7.2)
        span[part].append((y, y + h))
        if lab:
            text(fig, 0.225, y + h / 2, lab.replace("percentile", "pct."), rotation=90, ha="center", va="center", fontsize=7.2)
        y -= cap
    for part, lab in (("a", "(a) chosen for their colours"), ("b", "(b) chosen by a fixed rule")):
        lo, hi = min(s[0] for s in span[part]), max(s[1] for s in span[part])
        text(fig, 0.065, (lo + hi) / 2, lab, rotation=90, ha="center", va="center", fontsize=8)
    fig.savefig(out / "Fig2_examples.png")
    plt.close(fig)
    q.mc.write_rows(out / "Fig2_examples_picks.csv", [{"part": p, "rule": lab or "by hand, for colour", "image": img, "difference_to_best_other": d.get(img, float("nan")), "best_other": ts.best_other(img),
                                                       **{f"E {n}": ts.E(img, m) for n, m in F2 if m}} for p, lab, img, _, _ in data])
    print("  Fig. 2:", [r[2] for r in rows])


# ============================================================ Fig. 3
def fig3(out):
    plt = style()
    from matplotlib.patches import FancyBboxPatch
    import lu_rt
    import pipeline
    dec = pipeline.Decolorizer.load(q.frozen_two()[0][1])
    f = Path(FIG3_IMAGE)
    if not f.exists():
        f = Path(q.TestSet("Kodak-24").files[FIG3_IMAGE])
    rgb = q.load_rgb(f)
    st = dec.cues(rgb)
    k = dec.select(rgb, st)
    en = np.asarray(dec.last_logits, float)
    w = dec.w[k]
    grey = np.clip(np.tensordot(w, st, 1), 0, 1)
    K = len(dec.w)
    W, H = FULL, 3.42
    fig = plt.figure(figsize=(W, H))
    bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(0, H); bg.set_axis_off()

    def box(x, y, bw, bh, fc, ec="none", lw=0, r=0.06):
        bg.add_patch(FancyBboxPatch((x + r, y + r), bw - 2 * r, bh - 2 * r, boxstyle=f"round,pad={r},rounding_size={r}", fc=fc, ec=ec, lw=lw))

    def arrow(x0, y0, x1, y1, c="#3D4752"):
        bg.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=c, lw=1.4, shrinkA=0, shrinkB=0, mutation_scale=9))
    box(0, 2.00, W, H - 2.00, "#EEF2F9")
    box(0, 0, W, 1.92, "#FBF1EF")
    bg.text(0.10, H - 0.20, "Offline, once", fontsize=9, fontweight="bold")
    bg.text(0.10, 1.71, "For every frame", fontsize=9, fontweight="bold")
    y0, bh = 2.25, 0.72
    for x, bw, s in ((0.10, 1.20, "1,670 development\nimages"), (1.62, 1.42, "Search for the affine\nweighting with the\nbest contrast, per image"), (3.36, 1.10, "k-means\n(95 centres)\nand BT.709")):
        box(x, y0, bw, bh, "#F6F7F9", "#7C8791", 1.0)
        bg.text(x + bw / 2, y0 + bh / 2, s, ha="center", va="center", fontsize=8, linespacing=1.15)
    arrow(1.30, y0 + bh / 2, 1.61, y0 + bh / 2); arrow(3.04, y0 + bh / 2, 3.35, y0 + bh / 2); arrow(4.46, y0 + bh / 2, 4.74, y0 + bh / 2)
    lx, lw_ = 4.93, W - 4.93 - 0.12
    ax = fig.add_axes([lx / W, y0 / H, lw_ / W, bh / H])
    ax.imshow(dec.w.T, cmap="RdBu_r", vmin=-2, vmax=2, aspect="auto", interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks(range(dec.w.shape[1])); ax.set_yticklabels(["R", "G", "B", "C"][:dec.w.shape[1]], fontsize=7.5); ax.tick_params(length=0, pad=2)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#7C8791")
    bg.text(lx + lw_ / 2, y0 + bh + 0.06, f"List of {K} weightings", ha="center", fontsize=8)
    bg.text(lx + lw_, y0 - 0.15, "blue: negative, red: positive", ha="right", fontsize=7.2, color=DARK)
    # bottom row
    ar = rgb.shape[0] / rgb.shape[1]
    iw = 1.12; ih = min(1.05, iw * ar); yb = 0.50
    pic(fig, rgb, (0.10, yb, iw, ih)); bg.text(0.10 + iw / 2, yb + ih + 0.06, "Frame", ha="center", fontsize=8)
    cw, cx = 0.66, 1.52
    ch = cw * ar
    for n, (name, c) in enumerate(zip(("R", "G", "B", "Chroma"), st)):
        x, y = cx + (n % 2) * (cw + 0.05), yb + 0.44 - (n // 2) * (ch + 0.17) - 0.02
        pic(fig, np.clip(c, 0, 1), (x, y, cw, ch)); bg.text(x + cw / 2, y + ch + 0.035, name, ha="center", fontsize=7.5)
    bg.text(cx + cw + 0.025, yb + 0.42 + ch + 0.19, "Four cues", ha="center", fontsize=8)
    ax = fig.add_axes([3.48 / W, yb / H, 1.50 / W, 0.74 / H])
    lo = np.percentile(en, 5) - 0.35 * (en.max() - np.percentile(en, 5))
    ax.bar(np.arange(1, K + 1), np.maximum(en - lo, 0), width=1.0, color="#9AA5B1")
    ax.bar([k + 1], [en[k] - lo], width=2.2, color=RED)
    ax.set_xlim(0, K + 1); ax.set_yticks([]); ax.set_xticks([1, 32, 64, K]); ax.tick_params(labelsize=7.2, length=2); ax.set_ylabel("selection energy", fontsize=7.5)
    ax.set_xlabel("weighting", fontsize=7.5, labelpad=1)
    bg.text(3.48 + 0.75, yb + 0.84, "Score of every weighting\non 4,096 pixel pairs", ha="center", fontsize=8, linespacing=1.1)
    bg.text(3.48 + 0.75, 0.05, "a cheap bound rules most of them out", ha="center", fontsize=7.2, color=DARK)
    gx = W - 0.12 - iw
    pic(fig, grey, (gx, yb, iw, ih)); bg.text(gx + iw / 2, yb + ih + 0.06, "Weighted sum of the cues,\nlimited to [0, 1]", ha="center", fontsize=8, linespacing=1.1)
    bg.text(W - 0.10, yb - 0.17, "w = (" + ", ".join(f"{v:.2f}".replace("-", "\u2212") for v in w) + ")", ha="right", fontsize=7.5)
    ym = yb + ih / 2
    arrow(0.10 + iw + 0.02, ym, cx - 0.03, ym); arrow(cx + 2 * cw + 0.08, ym, 3.33, ym); arrow(5.02, ym, gx - 0.04, ym, RED)
    bg.text((5.02 + gx) / 2 - 0.02, ym + 0.06, "best", ha="center", fontsize=8, color="#A00D25")
    arrow(lx + 0.10, y0 - 0.05, 4.50, 1.70)
    fig.savefig(out / "Fig3_overview.png")
    plt.close(fig)
    q1 = lu_rt  # noqa: F841
    print(f"  Fig. 3: {f.name}, weighting {k}, w = {np.round(w, 2)}")


# ============================================================ Fig. 4
def fig4(out):
    plt = style()
    lat = {(r["device"], r["method"], int(float(r["size"]))): float(r["median_ms"]) for r in rows_of(R / "DEVICES" / "latency.csv")}
    T = {r["method"]: float(r["E"]) for r in rows_of(R / "TEST" / "table_Color250.csv")}
    pts = [("Proposed (frozen)", "ours_fast", "Proposed", (-7, 1), "right"), ("Proposed, RGB only (frozen)", "ours_lite_fast", "Proposed,\nRGB only", (-7, -6), "right"), ("GPEP/COPD 2026", "gpep_copd", "GPEP/COPD", (0, -12), "center"),
           ("Lu RT (brief text)", "lu_rt_brief_fast", "Lu RT (brief)", (-7, -3), "right"), ("Lu RT (code)", "lu_rt", "Lu RT (code)", (-7, -3), "right"), ("DeColorful-Net (expert A)", "dcn_a", "DeColorful-Net, A", (9, 8), "right"),
           ("cv2decolor", "cv2decolor", "cv2decolor", (7, -3), "left"), ("BT.709 + stretch", "bt709stretch", "BT.709\n+ stretch", (7, -6), "left"), ("BT.709", "bt709", "BT.709", (7, -3), "left")]
    fig, ax = plt.subplots(figsize=(COL, 2.55))
    ax.axvspan(0.001, 1000 / 30, color="#EAF4EA", zorder=0, lw=0)
    ax.axvline(1000 / 30, color="#2B7A3D", ls="--", lw=1.3, zorder=1)
    ax.text(1000 / 30 * 1.2, 0.888, "real-time: 30 FPS", color="#1F5E2D", fontsize=7.4, ha="left", va="top", rotation=90, fontweight="bold")
    for m, k, n, off, ha in pts:
        ours = m.startswith("Prop")
        x, y = lat["pc", k, 256], T[m]
        ax.scatter(x, y, s=34 if ours else 24, marker="o" if ours else "D", facecolor=RED if ours else "white", edgecolor=RED if ours else DARK, linewidth=1.1, zorder=3)
        ax.annotate(n, (x, y), xytext=off, textcoords="offset points", ha=ha, color="#A00D25" if ours else "black", fontweight="bold" if ours else "normal", fontsize=7.6, linespacing=1)
    ax.set_xscale("log"); ax.set_xlim(.008, 6000); ax.set_ylim(.775, .89)
    ax.set_xticks([.01, .1, 1, 10, 100, 1000]); ax.set_xticklabels(["0.01", "0.1", "1", "10", "100", "1,000"]); ax.minorticks_off()
    ax.set_xlabel("Time per frame (ms, PC, one thread)"); ax.set_ylabel("Mean E on Color250"); ax.tick_params(labelsize=7.6)
    fig.tight_layout(pad=.4)
    fig.savefig(out / "Fig4_speed_quality.png")
    plt.close(fig)


# ============================================================ Fig. 5
def fig5(out):
    """Weights that are not negative against weights of any sign (study D5); same percentile rule as Fig. 2(b)."""
    plt = style()
    import json
    import pipeline
    study = R / "D5"                                                # short list of 16 weightings, Vision Transformer as the rule
    arms = [("Simplex (convex) (reference)", "Not negative"), ("Affine (negative weights allowed, sum-to-one, clipped)", "Any sign")]
    meta = json.loads((study / "meta.json").read_text(encoding="utf-8"))["arms"]
    rows = {a: {} for a, _ in arms}
    for r in rows_of(study / "per_image.csv"):
        if r["arm"] in rows and r["seed"] == "0":
            rows[r["arm"]][r["image"]] = r
    A, B = arms[0][0], arms[1][0]
    diff = {i: float(rows[B][i]["E"]) - float(rows[A][i]["E"]) for i in rows[B] if i in rows[A]}
    books = {}
    for a, _ in arms:
        z = np.load(q.paths.ROOT / meta[a]["codebook"].replace("\\", "/"), allow_pickle=True)
        assert "_s0_" in meta[a]["codebook"]
        books[a] = (np.asarray(z["protos"], float), tuple(str(c) for c in z["cues"]))
    lab, gap, cap, mid = 0.16, 0.05, 0.30, 0.10
    t = (FULL - 2 * lab - mid - 4 * gap) / 6
    H = 2 * (t + cap)
    fig = plt.figure(figsize=(FULL, H))
    picks = []
    for n, (name, img) in enumerate(q.choose(diff)):
        f = ROOT / img.replace("\\", "/")
        u8 = np.asarray(cv2.resize(q.load_rgb(f), (256, 256), interpolation=cv2.INTER_AREA)) if DEV is None else DEV(img)
        sc = q.ContrastScorer(u8 / 255.0, **q.mc.FULL)
        x0, y0 = (n % 2) * (lab + 3 * t + 2 * gap + mid), (1 - n // 2) * (t + cap) + cap
        text(fig, x0 + 0.07, y0 + t / 2, {"median": "Median", "worst": "Minimum"}.get(name, name), rotation=90, ha="center", va="center", fontsize=7.6)
        tiles = [("Input", u8, None)]
        for a, s in arms:
            P, cues = books[a]
            g = pipeline.fuse(q.mc.cue_maps(u8, cues), P[int(rows[a][img]["pred"])])
            e = sc.E(g)
            assert abs(e - float(rows[a][img]["E"])) < 2e-6, (img, e, rows[a][img]["E"])
            tiles.append((s, g, e))
            picks.append({"rule": name, "image": img, "arm": a, "E": e, "difference": diff[img], "n_images": len(diff)})
        for j, (s, a, e) in enumerate(tiles):
            x = x0 + lab + j * (t + gap)
            pic(fig, a, (x, y0, t, t))
            text(fig, x + t / 2, y0 - 0.12, s, ha="center", fontsize=7.6)
            if e is not None:
                text(fig, x + t / 2, y0 - 0.24, f"E = {e:.3f}", ha="center", fontsize=7.6, fontweight="bold" if round(e, 3) == max(round(z[2], 3) for z in tiles if z[2]) else "normal")
    fig.savefig(out / "Fig5_convex_affine.png")
    plt.close(fig)
    q.mc.write_rows(out / "Fig5_convex_affine_picks.csv", picks)
    print("  Fig. 5:", [(p["rule"], p["image"].split("\\")[-1], round(p["E"], 3)) for p in picks])


DEV = None


def dev_pictures():
    """The 256 x 256 development pictures exactly as the studies used them."""
    pool = q.mc.dev_pool(1)
    where = {q.mc.norm_path(p): i for i, p in enumerate(pool.paths)}
    return lambda img: np.asarray(pool.imgs[where[q.mc.norm_path(img)]])


# ============================================================ Fig. 6
def fig6(out, names=("0340", "0544"), file="Fig6_landscapes.png"):
    """Ternary contour plots of E (S1): corners = best weighting, second separate maximum, BT.709."""
    plt = style()
    import matplotlib.tri as mtri
    fig = plt.figure(figsize=(COL, 1.98))
    lv = np.linspace(0.25, 0.90, 14)
    for n, name in enumerate(names):
        P = np.array([[float(v) for v in r.values()] for r in rows_of(R / "S1" / f"landscape_{name}.csv")])
        ax = fig.add_axes([0.03 + 0.50 * n, 0.32, 0.44, 0.52]); ax.set_aspect("equal"); ax.set_axis_off()
        x, y = P[:, 1] + 0.5 * P[:, 2], P[:, 2] * np.sqrt(3) / 2
        tc = ax.tricontourf(mtri.Triangulation(x, y), P[:, 3], levels=lv, cmap="viridis")
        ax.tricontour(mtri.Triangulation(x, y), P[:, 3], levels=lv, colors="white", linewidths=0.35)
        at = lambda a, b: P[np.argmin(abs(P[:, 0] - a) + abs(P[:, 1] - b)), 3]
        ax.text(0.0, -0.05, f"best\n{at(1, 0):.2f}", ha="center", va="top", fontsize=7.4, linespacing=1.0)
        ax.text(1.0, -0.05, f"second\n{at(0, 1):.2f}", ha="center", va="top", fontsize=7.4, linespacing=1.0)
        ax.text(0.5, -0.05, f"half-way\n{at(.5, .5):.2f}", ha="center", va="top", fontsize=7.4, linespacing=1.0)
        ax.text(0.5, 0.90, f"BT.709  {at(0, 0):.2f}", ha="center", va="bottom", fontsize=7.4)
        text(fig, 0.02 + n * COL / 2, 1.84, "(ab)"[0] + "ab"[n] + ")", fontsize=8)
        ax.set_xlim(-0.08, 1.08); ax.set_ylim(-0.02, 0.89)
        print(f"  {file.split('_')[0]} {name}: corners {at(1, 0):.4f} {at(0, 1):.4f} {at(0, 0):.4f}, half-way {at(.5, .5):.4f}")
    cax = fig.add_axes([0.20, 0.125, 0.60, 0.035])
    cb = fig.colorbar(tc, cax=cax, orientation="horizontal", ticks=[0.3, 0.5, 0.7, 0.9]); cb.ax.tick_params(labelsize=7.2, length=2, pad=1)
    text(fig, COL * 0.19, 1.98 * 0.125, "E", ha="right", fontsize=8)
    fig.savefig(out / file)
    plt.close(fig)


# ============================================================ Fig. 7
def fig7(out):
    plt = style()
    lat = {}
    for r in rows_of(R / "DEVICES" / "latency.csv"):
        lat.setdefault((r["device"], r["method"]), {})[int(float(r["size"]))] = float(r["median_ms"])
    M = [("cv2decolor", "cv2decolor", DARK, "-", "D", 1.4), ("Proposed", "ours_fast", RED, "-", "o", 2.2), ("Proposed, RGB only", "ours_lite_fast", "#D97800", "-.", "^", 1.5),
         ("Lu RT (brief)", "lu_rt_brief_fast", "#1F5FA8", "--", "s", 1.4), ("BT.709", "bt709", "#8A8A8A", ":", "v", 1.3)]
    fig, axs = plt.subplots(1, 3, figsize=(FULL, 2.65), sharey=True)
    for ax, dv, t in zip(axs, ("pc", "laptop", "pi5"), ("(a) PC (Ryzen 5 7600X)", "(b) Laptop (Ryzen 7 4700U)", "(c) Raspberry Pi 5")):
        ax.axhspan(0.03, 1000 / 30, color="#EAF4EA", zorder=0, lw=0)
        ax.axhline(1000 / 30, color="#2B7A3D", lw=1.8, zorder=2)
        for n, k, c, ls, mk, lw in M:
            s = sorted(lat[dv, k])
            ax.plot(s, [lat[dv, k][z] for z in s], color=c, ls=ls, marker=mk, ms=4, lw=lw, label=n, zorder=3)
        ax.text(146, 1000 / 30 * 0.88, "real-time: 30 FPS", color="#1F5E2D", fontsize=7.0, fontweight="bold", ha="left", va="top", zorder=4)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_ylim(0.05, 1500); ax.set_xlim(140, 1180)
        ax.set_xticks([160, 256, 512, 1024]); ax.set_xticklabels(["160²", "256²", "512²", "1024²"]); ax.minorticks_off()
        ax.set_yticks([0.1, 1, 10, 100, 1000]); ax.set_yticklabels(["0.1", "1", "10", "100", "1,000"])
        ax.set_title(t, loc="left", fontsize=8); ax.set_xlabel("Image size (256² = 256×256 pixels)"); ax.yaxis.grid(True, color="#E3E3E3", lw=.6); ax.set_axisbelow(True); ax.tick_params(labelsize=7.6)
    axs[0].set_ylabel("Time per frame (ms)")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncols=5, frameon=False, fontsize=7.8, handlelength=2.6, columnspacing=1.6)
    fig.tight_layout(pad=.4, rect=(0, 0.075, 1, 1), w_pad=0.8)
    fig.savefig(out / "Fig7_latency.png")
    plt.close(fig)


# ============================================================ Fig. 8
def fig8(out):
    plt = style()
    from decolorizers import get_any
    import pipeline
    inp = out / "fig8 inputs"
    dec = pipeline.Decolorizer.load(q.frozen_two()[0][1])
    cv = get_any(q.et.RUN_KEYS["cv2decolor"])

    def three(dv, state, snap):
        f = inp / f"{dv}_{state}.png"
        if f.exists():
            a = q.load_rgb(f); src = f.name
            if a.shape[1] > 512:                                       # computed at the working width of the demo picture
                a = cv2.resize(a, (512, round(512 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
            return src, a, np.clip(np.asarray(cv(a), float), 0, 1), np.clip(dec(a), 0, 1)
        d = SNAPS / f"snaps_{dv}"
        rd = lambda k: q.load_rgb(d / f"{snap}_{k}.png")
        a = rd("input")
        other = d / f"{snap}_cv2decolor.png"
        c = rd("cv2decolor")[..., 0] / 255.0 if other.exists() else np.clip(np.asarray(cv(a), float), 0, 1)
        return snap + ("" if other.exists() else " (cv2decolor computed here)"), a, c, rd("ours")[..., 0] / 255.0

    def crop(a, asp=4 / 3):
        h, w = a.shape[:2]
        if w / h > asp:
            c = round(h * asp); s = (w - c) // 2; return a[:, s:s + c]
        c = round(w / asp); s = (h - c) // 2
        return a[s:s + c]
    lab, gap, mid, head = 0.17, 0.035, 0.12, 0.19
    pw = (FULL - 0.12) / 2; ph = pw * 0.45
    w = (FULL - lab - mid - 4 * gap) / 6; h = w * 3 / 4
    H = head + ph + 0.10 + 2 * head + 3 * h + 2 * gap
    fig = plt.figure(figsize=(FULL, H))
    for n, (t, f, (l, r, tp, bt)) in enumerate(FIG8_PHOTOS):
        with Image.open(f) as im:
            a = np.asarray(ImageOps.exif_transpose(im).convert("RGB"))
        a = a[int(tp * a.shape[0]):int(bt * a.shape[0]), int(l * a.shape[1]):int(r * a.shape[1])]
        a = crop(a, pw / ph)
        a = cv2.resize(a, (1500, round(1500 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
        pic(fig, a, (n * (pw + 0.12), H - head - ph, pw, ph)); text(fig, n * (pw + 0.12), H - head + 0.055, t, fontsize=8)
    top = H - head - ph - 0.10
    log = []
    for s, (state, t, snaps) in enumerate((("on", "(c) Lights on", FIG8_ON), ("off", "(d) Lights off, one flashlight", FIG8_OFF))):
        x0 = lab + s * (3 * w + 2 * gap + mid)
        text(fig, x0, top - 0.13, t, fontsize=8)
        for j, n in enumerate(("Input", "cv2decolor", "Proposed")):
            text(fig, x0 + j * (w + gap) + w / 2, top - head - 0.12, n, ha="center", fontsize=7.6, fontweight="bold" if j == 2 else "normal")
        for i, (dv, name) in enumerate((("pc", "PC"), ("laptop", "Laptop"), ("pi5", "Raspberry Pi 5"))):
            src, a, c, o = three(dv, state, snaps[dv])
            log.append((dv, state, src))
            y = top - 2 * head - (i + 1) * h - i * gap
            if s == 0:
                text(fig, 0.07, y + h / 2, name, rotation=90, ha="center", va="center", fontsize=7.6)
            for j, z in enumerate((a, c, o)):
                pic(fig, crop(z), (x0 + j * (w + gap), y, w, h))
    fig.savefig(out / "Fig8_live_demo.png")
    plt.close(fig)
    for x in log:
        print("  Fig. 8:", *x)


# ============================================================ supplement
def figS1(out):
    """Average ranks of E with half of the Nemenyi critical difference on each side (cd_<set>.csv, TEST.md)."""
    import re
    plt = style()
    md = (R / "TEST" / "TEST.md").read_text(encoding="utf-8")
    cds = [float(v) for v in re.findall(r"Nemenyi CD \(alpha 0\.05\) = ([0-9]+[.][0-9]+)", md)]      # one per set, in the order of the sets
    short = {"Proposed (frozen)": "Proposed", "Proposed, RGB only (frozen)": "Proposed, RGB only", "GPEP/COPD 2026": "GPEP/COPD", "Lu RT (brief text)": "Lu RT (brief)",
             "DeColorful-Net (expert A)": "DeColorful-Net A", "DeColorful-Net (expert B)": "DeColorful-Net B", "DeColorful-Net (expert C)": "DeColorful-Net C"}
    fig, axs = plt.subplots(1, 3, figsize=(161 * MM, 79 * MM))
    data = [rows_of(R / "TEST" / f"cd_{s}.csv") for s in ("Color250", "Cadik", "Kodak-24")]
    most = max(len(d) for d in data)
    for ax, d, cd, t in zip(axs, data, cds, ("(a) Color250", "(b) \u010cad\u00edk", "(c) Kodak-24")):
        for i, r in enumerate(d):
            ours, x = r["method"].startswith("Proposed"), float(r["avg_rank"])
            c = RED if ours else DARK
            ax.errorbar(x, i, xerr=cd / 2, color=c, capsize=2, lw=1, capthick=1, zorder=2)
            ax.scatter(x, i, s=26 if ours else 18, marker="o" if ours else "D", facecolor=c if ours else "white", edgecolor=c, linewidth=1, zorder=3)
        ax.set_ylim(most - 0.4, -0.6); ax.set_xlim(0, len(d) + (1 if len(d) > 11 else 0.5))
        ax.set_yticks(range(len(d))); ax.set_yticklabels([short.get(r["method"], r["method"]) for r in d], fontsize=7)
        ax.set_xticks([0, 10] if len(d) > 11 else [0, 5, 10]); ax.tick_params(labelsize=7); ax.grid(axis="x", color="#DDDDDD", lw=0.6); ax.set_axisbelow(True)
        ax.set_title(t, loc="left", fontsize=8); ax.set_xlabel("Average rank of E")
    fig.tight_layout(pad=0.3)
    fig.savefig(out / "FigS1_average_ranks.png")
    plt.close(fig)


def figS2(out):
    """BT.709 grey-level difference of pairs of pixels with almost equal lightness (E3_hist.csv)."""
    plt = style()
    fig, ax = plt.subplots(figsize=(3.5, 2.2))
    h = rows_of(R / "TEST" / "E3_hist.csv")
    for s, n, c, ls in (("Color250", "Color250", "#1F5FAE", "-"), ("Cadik", "\u010cad\u00edk", "#D97B00", "--"), ("Kodak-24", "Kodak-24", "#2B8A4A", ":")):
        d = [(float(r["dY709_bin_start"]), float(r["pairs"])) for r in h if r["set"] == s]
        tot = sum(v for _, v in d)
        ax.plot([b + 0.5 for b, _ in d], [100 * v / tot for _, v in d], color=c, ls=ls, lw=1.5, label=n)
    ax.set_xlim(0, 20); ax.set_ylim(0, None); ax.set_xticks([0, 5, 10, 15, 20])
    ax.set_xlabel("Difference in BT.709 grey level"); ax.set_ylabel("Share of the pairs (%)"); ax.legend(frameon=False)
    fig.tight_layout(pad=0.4)
    fig.savefig(out / "FigS2_iso_pairs.png")
    plt.close(fig)


def figS4(out):
    fig6(out, ("0054", "baseballdiamond76"), "FigS4_landscapes.png")


def figS13(out):
    """More frames of the live runs, (see the text at the top)."""
    inp = out / "figS13 inputs"
    plt = style()
    made = {}

    def three(dv, k):
        f = inp / f"{dv}_{k}.png"
        if f.exists():                                                   # own picture: both conversions are computed here
            if not made:
                from decolorizers import get_any
                import pipeline
                made["dec"], made["cv"] = pipeline.Decolorizer.load(q.frozen_two()[0][1]), get_any(q.et.RUN_KEYS["cv2decolor"])
            a = q.load_rgb(f)
            if a.shape[1] > 512:
                a = cv2.resize(a, (512, round(512 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
            return f.name, a, np.clip(np.asarray(made["cv"](a), float), 0, 1), np.clip(made["dec"](a), 0, 1)
        d, sn = SNAPS / f"snaps_{dv}", FIGS13_SNAPS[k - 1][dv]
        return sn, q.load_rgb(d / f"{sn}_input.png"), q.load_rgb(d / f"{sn}_cv2decolor.png")[..., 0] / 255.0, q.load_rgb(d / f"{sn}_ours.png")[..., 0] / 255.0
    lab, gap, mid, head = 0.17, 0.035, 0.12, 0.19
    w = (FULL - lab - mid - 4 * gap) / 6; h = w * 3 / 4
    H = 2 * head + 3 * h + 2 * gap
    fig = plt.figure(figsize=(FULL, H))
    for k in (1, 2):
        x0 = lab + (k - 1) * (3 * w + 2 * gap + mid)
        text(fig, x0, H - 0.13, FIGS13_TITLES[k - 1], fontsize=8)
        for j, n in enumerate(("Input", "cv2decolor", "Proposed")):
            text(fig, x0 + j * (w + gap) + w / 2, H - head - 0.12, n, ha="center", fontsize=7.6, fontweight="bold" if j == 2 else "normal")
        for i, (dv, name) in enumerate((("pc", "PC"), ("laptop", "Laptop"), ("pi5", "Raspberry Pi 5"))):
            src, *pics = three(dv, k)
            print("  Fig. S13:", dv, k, src)
            y = H - 2 * head - (i + 1) * h - i * gap
            if k == 1:
                text(fig, 0.07, y + h / 2, name, rotation=90, ha="center", va="center", fontsize=7.6)
            for j, z in enumerate(pics):
                b, c = z.shape[:2]
                if c / b > 4 / 3:
                    m = round(b * 4 / 3); s = (c - m) // 2; z = z[:, s:s + m]
                else:
                    m = round(c * 3 / 4); s = (b - m) // 2; z = z[s:s + m]
                pic(fig, z, (x0 + j * (w + gap), y, w, h))
    fig.savefig(out / "FigS13_live_more.png")
    plt.close(fig)


def figS14(out):
    """All weightings of the frozen list applied to the picture of Fig. 3; the chosen one is framed."""
    plt = style()
    from matplotlib.patches import Rectangle
    import pipeline
    dec = pipeline.Decolorizer.load(q.frozen_two()[0][1])
    f = Path(FIG3_IMAGE)
    if not f.exists():
        f = Path(q.TestSet("Kodak-24").files[FIG3_IMAGE])
    rgb = q.load_rgb(f)
    st = dec.cues(rgb)
    k, K, ar = dec.select(rgb, st), len(dec.w), rgb.shape[0] / rgb.shape[1]
    grey = lambda w: np.clip(np.tensordot(w, st, 1), 0, 1)
    nc, gap, cap = 12, 0.035, 0.13
    nr = -(-K // nc)
    w = (FULL - (nc - 1) * gap - 0.02) / nc; h = w * ar
    bw = (FULL - 2 * 0.10 - 0.02) / 3; bh = bw * ar
    H = 0.19 + bh + 0.26 + nr * (h + cap) + 0.01
    fig = plt.figure(figsize=(FULL, H))
    for n, (t, a) in enumerate((("(a) Input", rgb), ("(b) Weighting 0 (BT.709)", grey(dec.w[0])), (f"(c) Weighting {k}, the chosen one", grey(dec.w[k])))):
        pic(fig, a, (0.01 + n * (bw + 0.10), H - 0.19 - bh, bw, bh)); text(fig, 0.01 + n * (bw + 0.10), H - 0.13, t, fontsize=8)
    top = H - 0.19 - bh - 0.26
    text(fig, 0.01, top + 0.07, f"(d) All {K} weightings of the list", fontsize=8)
    for i in range(K):
        x, y = 0.01 + (i % nc) * (w + gap), top - cap - (i // nc) * (h + cap) - h
        a = cv2.resize(grey(dec.w[i]).astype(np.float32), (round(w * 400), round(h * 400)), interpolation=cv2.INTER_AREA).astype(float)
        ax = pic(fig, a, (x, y, w, h))
        text(fig, x + w / 2, y + h + 0.025, str(i), ha="center", fontsize=6.6, fontweight="bold" if i == k else "normal", color=RED if i == k else "#222222")
        if i == k:
            ax.add_patch(Rectangle((0, 0), 1, 1, transform=ax.transAxes, fill=False, ec=RED, lw=2.0, clip_on=False))
    fig.savefig(out / "FigS14_all_weightings.png")
    plt.close(fig)
    print(f"  Fig. S14: {f.name}, weighting {k} of 0 to {K - 1} chosen")


# ============================================================ Fig. 9
def fig9(out, n=3):
    plt = style()
    ts = q.TestSet("Color250")
    d = {i: ts.E(i, q.OURS) - ts.E(i, "BT.709") for i in ts.rows if i not in ts.dups}
    rows = [q.comparison_row(ts, img, f"{d[img]:+.3f}".replace("-", "\u2212")) for img in sorted(d, key=lambda k: (d[k], k))[:n]]
    left, gap, cap = 0.22, 0.05, 0.30
    nc = max(len(r[1]) for r in rows)
    w = (FULL - left - gap * (nc - 1)) / nc
    hs = [min(1.0 * w, max(w * p.shape[0] / p.shape[1] for p, _ in r[1])) for r in rows]
    fig = plt.figure(figsize=(FULL, sum(hs) + cap * len(rows)))
    y = sum(hs) + cap * len(rows)
    for (lab, pics), h in zip(rows, hs):
        y -= h
        text(fig, 0.09, y + h / 2, lab, rotation=90, ha="center", va="center", fontsize=7.6)
        for k, (p, c) in enumerate(pics):
            if p.shape[0] / p.shape[1] > h / w + 0.01:
                t = int(round(p.shape[1] * h / w)); s = (p.shape[0] - t) // 2; p = p[s:s + t]
            x = left + k * (w + gap)
            pic(fig, p, (x, y, w, h))
            text(fig, x + w / 2, y - 0.03, c.replace("Proposed, RGB only", "RGB-only variant"), va="top", ha="center", fontsize=7.2, linespacing=1.05)
        y -= cap
    fig.savefig(out / "Fig9_failures.png")
    plt.close(fig)


def main():
    global DEV
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+", default=[str(n) for n in range(1, 10)])
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    out = Path(a.out) if a.out else ROOT / "figures" / "redrawn"
    out.mkdir(parents=True, exist_ok=True)
    for d in ("fig8 inputs", "figS13 inputs"):
        (out / d).mkdir(exist_ok=True)
    if "5" in a.only:
        DEV = dev_pictures()
    for n in a.only:
        print(f"Fig. {n} ...", flush=True)
        globals()[f"fig{n}"](out)
    print("written to", out)


if __name__ == "__main__":
    main()
