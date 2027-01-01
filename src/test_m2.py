"""test_m2.py -- self-tests of the code.

Runs on a small synthetic image set in a temporary folder (nothing in the repository is written),
with worker processes started the Windows way ("spawn"). Takes a few minutes on the CPU.

    python src/test_m2.py

Checks: every new scorer equals metrics.py exactly; cue maps equal pipeline.cue_stack;
the BT.709 safeguard; splits (stratified, disjoint, leave-one-source-out); every codebook
method; the test-image guard; the oracle never below BT.709; a full mini ablation with
statistics; the lookup path equals direct re-scoring; regression and blends; the numpy
export equals the PyTorch selector and loads in pipeline.py; freeze; G1 and G2.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv)

import multiprocessing as mp                      # noqa: E402
import shutil                                     # noqa: E402
import tempfile                                   # noqa: E402
from pathlib import Path                          # noqa: E402

import numpy as np                                # noqa: E402
from PIL import Image                             # noqa: E402

import paths                                      # noqa: E402

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""), flush=True)


def synth(rng, h=300, w=280):
    yy, xx = np.mgrid[0:h, 0:w] / max(h, w)
    img = np.zeros((h, w, 3))
    for _ in range(5):
        c = rng.random(3)
        cy, cx, r = rng.random(), rng.random(), 0.1 + 0.3 * rng.random()
        m = np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (2 * r * r))[..., None]
        img = img * (1 - m) + c * m
    img += 0.03 * rng.standard_normal(img.shape)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def _worker_root(_):
    import paths as p
    return str(p.ROOT)


def redirect(root):
    paths.ROOT = root
    paths.OUT = root
    paths.ARTIFACTS = root / "artifacts"
    paths.CODEBOOKS = paths.ARTIFACTS / "codebooks"
    paths.SELECTORS = paths.ARTIFACTS / "selectors"
    paths.TARGETS = paths.ARTIFACTS / "targets"
    paths.RUN_CACHE = root / "cache"
    paths.FROZEN = root / "models"
    paths.RESULTS = root / "results"
    paths.SPLITS = root / "splits"


LAYOUT = {   # same folder and file-name patterns as in data/README.md
    "UCM": lambda c, k: f"data\\UCM\\Images\\{c}\\{c}{k:02d}.tif",
    "AID": lambda c, k: f"data\\AID\\data\\{c.capitalize()}\\{c}_{k + 1}.jpg",
    "DIV2K": lambda c, k: f"data\\DIV2K\\DIV2K_train_HR\\{k + 1:04d}.png",
}


def _save(rng, rel, root):
    p = root / rel.replace("\\", "/")
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(synth(rng)).save(p, quality=95) if rel.endswith(".jpg") else Image.fromarray(synth(rng)).save(p)


def make_dataset(root, n_per=12):
    rng = np.random.default_rng(0)
    pool = []
    for src in ("UCM", "AID", "DIV2K"):
        for k in range(n_per):
            c = ("agricultural", "beach")[k % 2] if src == "UCM" else ("airport", "beach")[k % 2]
            rel = LAYOUT[src](c, k // 2 if src != "DIV2K" else k)
            _save(rng, rel, root)
            pool.append(rel)
    for c in ("agricultural", "beach"):          # UCM images outside the development pool (downstream val/test)
        for k in range(n_per // 2, n_per // 2 + 4):
            _save(rng, LAYOUT["UCM"](c, k), root)
    test = root / "data" / "Kodak" / "kodim01.png"
    test.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(synth(rng)).save(test)
    (root / "splits").mkdir(exist_ok=True)
    (root / "splits" / "dev_pool.txt").write_text("# test pool\n" + "\n".join(pool) + "\n", encoding="utf-8")
    import m2common as mc
    h = mc.pixel_hash_file(test)
    (root / "splits" / "exclude_test_benchmarks.txt").write_text(
        f"# Group A\n# sha1<TAB>path\n{h}\tdata\\Kodak\\kodim01.png\n", encoding="utf-8")
    return pool, "data\\Kodak\\kodim01.png"


def main():
    mp.set_start_method("spawn", force=True)       # as on Windows
    tmp = Path(tempfile.mkdtemp(prefix="m2test_"))
    try:
        redirect(tmp)
        import m2common as mc
        import metrics
        import pipeline
        from fast_metrics import ContrastScorer
        pool_list, test_img = make_dataset(tmp)
        W = 2
        PLAN.workers = max(2, PLAN.workers)       # always test real worker processes, also on a 2-core machine
        roots = set(mc.pmap(_worker_root, range(4), 2))
        check("spawned workers see the same folders as the main process", roots == {str(tmp)}, ", ".join(sorted(roots)))
        print("1. scorers and cue maps")
        rng = np.random.default_rng(1)
        img = synth(rng, 64, 64)
        rgb = img / 255.0
        g1, g2 = rgb.mean(-1), rgb @ [0.2126, 0.7152, 0.0722]
        iso = mc.IsoScorer(rgb, **mc.ISO)
        check("IsoScorer == metrics.isoluminant_ccpr", all(
            np.isclose(iso.ccpr_iso(g), metrics.isoluminant_ccpr(rgb, g)["CCPR_iso"], equal_nan=True) for g in (g1, g2)))
        sc = mc.ImageScorer(img, mc.REF_CUES)
        w = np.array([0.3, 0.4, 0.2, 0.1])
        gray = pipeline.fuse(pipeline.cue_stack(img, (0, 1, 2, 4)), w)
        full = sc.full(w)
        check("full E == metrics.contrast_metrics", full["E"] == metrics.contrast_metrics(rgb, gray)["E"])
        check("quick E == ContrastScorer(quick)", sc.quick(w) == ContrastScorer(rgb, **mc.QUICK).E(gray))
        check("cue maps == pipeline.cue_stack", np.array_equal(mc.cue_maps(img, mc.REF_CUES), pipeline.cue_stack(img, (0, 1, 2, 4))))
        six = mc.cue_maps(img, mc.CUE_ALL)
        check("INVCHROMA == 1 - CHROMA", np.allclose(six[5], 1 - six[4]))
        check("to5 keeps pipeline order; refuses INVCHROMA weight",
              np.allclose(mc.to5(np.array([[0.2, 0.3, 0.1, 0.4]]), mc.REF_CUES), [[0.2, 0.3, 0.1, 0, 0.4]]) and
              mc.to5(np.array([[0.2, 0.3, 0.1, 0, 0.2, 0.2]]), mc.CUE_ALL) is None)

        ok = True
        for name in mc.CHROMA_VARIANTS:
            v = mc.chroma_variant(img, name)
            ok &= v.shape == img.shape[:2] and np.isfinite(v).all() and v.min() >= 0 and v.max() <= 1
        check("all 11 chroma variants are finite maps in [0,1]", ok)
        Wa = mc.project(np.array([[0.5, 0.7, -0.4, 0.1]]), "affine")
        Ws = mc.project(np.array([[0.5, 0.7, -0.4, 0.1]]), "simplex")
        check("constraint projections (affine sums to 1 keeping signs; simplex non-negative)",
              np.isclose(Wa.sum(), 1) and (Wa < 0).any() and np.isclose(Ws.sum(), 1) and (Ws >= 0).all())
        st = mc.ImageScorer(img, mc.REF_CUES, mode="stretch").gray(w)
        check("stretch fusion spans [0,1]", np.isclose(st.min(), 0) and np.isclose(st.max(), 1, atol=1e-6))

        print("2. pool, cache, test-image guard, splits")
        pool = mc.dev_pool(W)
        check("pool cached at 256 px, hash-checked", pool.imgs.shape == (36, 256, 256, 3) and pool.checked)
        check("cached image == cue_search-style decode", np.array_equal(pool.imgs[5], mc.load256(pool_list[5])))
        th = pool.thumbs(128)
        check("thumbnail == pipeline.thumbnail", np.allclose(th[3], pipeline.thumbnail(pool.imgs[3], 128).transpose(2, 0, 1)))
        bad = tmp / "splits" / "bad_pool.txt"
        bad.write_text("\n".join(pool_list[:3] + [test_img]), encoding="utf-8")
        try:
            mc.Pool(mc.read_list(bad), "bad", 1, mc.load_exclusion(tmp / "splits" / "exclude_test_benchmarks.txt"))
            check("a test image in the pool stops the run", False)
        except SystemExit:
            check("a test image in the pool stops the run", True)
        tr, te = mc.dev_split(pool.src, 0)
        tr1, te1 = mc.dev_split(pool.src, 1)
        check("split: 25 % per source, disjoint, seed-dependent",
              len(te) == 9 and not set(tr) & set(te) and all((pool.src[te] == s).sum() == 3 for s in mc.SOURCES)
              and not np.array_equal(te, te1) and np.array_equal(te, mc.dev_split(pool.src, 0)[1]))
        trl, tel = mc.make_split("loso:AID", pool.src, 0)
        check("leave-one-source-out has no held source in training",
              set(pool.src[tel]) == {"AID"} and "AID" not in set(pool.src[trl]) and len(trl) + len(tel) == 36)

        print("3. oracle (targets_v2) and the BT.709 safeguard")
        import targets_v2
        tf = paths.TARGETS / "t_rgbchroma_dev.csv"
        targets_v2.compute_targets(pool, mc.REF_CUES, tf, W)
        T = mc.load_targets(tf, pool, mc.REF_CUES)
        check("oracle never below BT.709", np.all(T["E_oracle"] >= T["E_fixed"]) and np.allclose(T["W"].sum(1), 1))
        txt = tf.read_text(encoding="utf-8").splitlines()
        hdr, row = txt[0].split(","), txt[1].split(",")
        row[hdr.index("E_oracle")] = str(float(row[hdr.index("E_fixed")]) - 0.01)
        f2 = paths.TARGETS / "t_check.csv"
        f2.write_text("\n".join([txt[0], ",".join(row)] + txt[2:]) + "\n", encoding="utf-8")
        T2 = mc.load_targets(f2, pool, mc.REF_CUES)
        check("loader turns a below-BT.709 oracle into BT.709",
              np.allclose(T2["W"][0], mc.bt709_weights(mc.REF_CUES)) and T2["E_oracle"][0] == T2["E_fixed"][0])

        print("4. codebook methods")
        import codebook_v2 as cbk
        Wf = T["W"][tr]
        ok = True
        for m in ("kmeans", "kmedoids", "gmm", "grid"):
            P = cbk.fit(Wf, mc.REF_CUES, m, 6, 0)
            ok &= P.shape == (6, 4) and np.allclose(P.sum(1), 1) and (P >= 0).all() and np.allclose(P[0], mc.bt709_weights(mc.REF_CUES))
        check("kmeans/kmedoids/gmm/grid: K rows on the simplex, BT.709 first", ok)
        Pf = cbk.fit(Wf, mc.REF_CUES, "facility", 5, 0, pool=pool, idx_fit=tr, workers=W)
        check("facility location: K rows, BT.709 first", Pf.shape == (5, 4) and np.allclose(Pf[0], mc.bt709_weights(mc.REF_CUES)))
        check("lu66 grid has 66 points", cbk.fit(Wf, mc.REF_CUES, "lu66", 66, 0).shape == (66, 4))
        Pn = cbk.fit(Wf, mc.REF_CUES, "kmeans", 6, 0, bt709=False)
        Pd = cbk.fit(Wf, mc.REF_CUES, "kmeans", 6, 0, drop_nearest=True)
        check("D10 variants: no forced BT.709 (6 centroids); nearest removed (5, BT.709 kept)",
              len(Pn) == 6 and len(Pd) == 5 and np.allclose(Pd[0], mc.bt709_weights(mc.REF_CUES)))

        print("5. mini ablation end to end (2 seeds, 3 epochs)")
        import ablate
        ablate.REF.update(epochs=3, K=6)
        ablate.STUDIES["T1"] = ("test", [(f"ref {ablate.R}", {}), ("hard", {"target": "hard"}),
                                         ("top2", {"infer": "top2"}), ("vit_lu3", {"infer": "top3_lu"}), ("reg", {"formulation": "reg_proj"}),
                                         ("single", {"virtual": "single"}), ("knn", {"selector": "knn"}),
                                         ("f32", {"precision": "float32"}), ("ch_a", {"cues": "R,G,B,CH_A"}),
                                         ("affine", {"constraint": "affine"}), ("stretch", {"constraint": "stretch"}),
                                         ("screen", {"screen": "q1_2500"}), ("linear", {"selector": "linear", "lr": 1e-3}),
                                         ("lu_cb", {"virtual": "lu_code"}),
                                         ("lu66_brief", {"cb_method": "lu66", "K": 66, "virtual": "lu_brief"}),
                                         ("aff_rescaled", {"constraint": "affine_stretch"}),
                                         ("rgb_aff_lu", {"cues": "R,G,B", "constraint": "affine", "virtual": "lu_brief"}),
                                         ("aff_lu", {"constraint": "affine", "virtual": "lu_brief"}),
                                         ("aff_lu_clip", {"constraint": "affine", "virtual": "lu_brief_clip"}),
                                         ("aff_lu_cap0", {"constraint": "affine", "virtual": "lu_brief_clip", "cap": 0.0})])
        ctx = ablate.Context(W)
        table = ablate.run_study("T1", [0, 1], W, ctx=ctx)
        out = paths.RESULTS / "T1"
        check("table.md, table.csv, per_image.csv written", all((out / f).exists() for f in ("table.md", "table.csv", "per_image.csv")))
        bad = [t["arm"] for t in table if "(reference)" not in t["arm"]
               and not (np.isfinite(t["p_image_holm"]) or t["dE_vs_ref"] == 0)]
        check("20 arms with statistics (p undefined only where an arm equals the reference)",
              len(table) == 20 and all(np.isfinite(t["E"]) for t in table) and not bad, f"bad: {bad}" if bad else
              "; ".join(f"{t['arm']} E {t['E']:.3f}" for t in table))
        import lu_rt
        import codebook_v2
        g66 = codebook_v2.lu66(mc.REF_CUES)
        same = [lu_rt.select_from_cues(np.asarray(im), mc.cue_maps(np.asarray(im), mc.REF_CUES), g66, v) == lu_rt.select(np.asarray(im), v)
                for im in ctx.pool.imgs for v in ("code", "brief")]
        lu = lu_rt.LuRT("code")
        g = lu(ctx.pool.imgs[0])
        w = lu.last
        manual = np.floor(np.asarray(ctx.pool.imgs[0], float) @ w + 0.5) / 255
        check("Lu RT: D23's Lu-grid + Lu-energy cell = the decolorizer's own choice; output = chosen weights, 8-bit rounded",
              all(same) and np.allclose(g, manual) and np.allclose(g66, lu_rt.GRID[:, [0, 1, 2]] @ np.eye(3, 4)),
              f"{sum(same)}/{len(same)} choices equal")
        # A3: energy on the clipped grey and the clipping cap
        conv = [lu_rt.select_from_cues(np.asarray(im), mc.cue_maps(np.asarray(im), mc.REF_CUES), g66, "brief",
                                       clip=True, cap=0.0) == lu_rt.select(np.asarray(im), "brief") for im in ctx.pool.imgs]
        im1 = np.asarray(ctx.pool.imgs[0])
        st2 = mc.cue_maps(im1, ("R", "G"))
        wild = np.array([[3.0, -2.0], [0.5, 0.5]])                # candidate 0 leaves [0, 1] on most pixels
        o0 = float(np.mean(((st2.T @ wild[0]) < 0) | ((st2.T @ wild[0]) > 1)))
        pick_cap = lu_rt.select_from_cues(im1, st2, wild, "brief", clip=True, cap=0.0)
        tab = {t["arm"]: t for t in table}
        check("energy on the clipped grey: same choice as Lu's for convex candidates; a cap of 0 excludes a clipping candidate; "
              "capped arm clips no more than the uncapped one",
              all(conv) and o0 > 0.05 and pick_cap == 1
              and tab["aff_lu_cap0"]["OOR"] <= tab["aff_lu"]["OOR"] + 1e-12,
              f"convex {sum(conv)}/{len(conv)}; OOR capped {tab['aff_lu_cap0']['OOR']:.3f} % vs {tab['aff_lu']['OOR']:.3f} %")
        a3 = ablate.STUDIES["A3"][1]
        check("A3 arms all select with Lu's energy (no training) and name exactly one reference",
              all(dict(ablate.REF, **o).get("virtual") in ablate.LU_VIRTUAL for _, o in a3)
              and sum("(reference)" in n for n, _ in a3) == 1)
        cues, T, tr0, te0, CB, _ = ablate.get_codebook(ctx, dict(ablate.REF), 0, "dev")
        pred = np.arange(len(te0)) % len(CB["protos"])
        direct = mc.score_weights(ctx.pool, cues, te0, CB["protos"][pred], W)
        check("lookup table == direct re-scoring of the same prototype",
              np.allclose(CB["E"][te0, pred], direct["E"]) and np.allclose(CB["CCPR_iso"][te0, pred], direct["CCPR_iso"], equal_nan=True))
        f32 = mc.score_weights(ctx.pool, cues, te0, CB["protos"][pred], W, precision="float32")
        check("float32 cue maths changes E by < 1e-3", np.max(np.abs(f32["E"] - direct["E"])) < 1e-3,
              f"max |dE| = {np.max(np.abs(f32['E'] - direct['E'])):.1e}")
        import selectors_v2 as sv
        v = np.array([[0.5, 0.9, -0.2, 0.1], [2.0, -1.0, 0.0, 0.0]])
        pv = sv.project_simplex(v)
        check("simplex projection", np.allclose(pv.sum(1), 1) and (pv >= 0).all())
        runs = paths.RESULTS / "_runs"
        n0 = len(list(runs.glob("*.json")))
        ablate.STUDIES["T2"] = ("test", [(f"another name for ref {ablate.R}", {}), ("hard again", {"target": "hard"})])
        t2 = ablate.run_study("T2", [0, 1], W, ctx=ctx)
        e1 = next(t["E"] for t in table if "(reference)" in t["arm"])
        e2 = next(t["E"] for t in t2 if "(reference)" in t["arm"])
        check("finished runs are reused across studies (same reference numbers, nothing retrained)",
              len(list(runs.glob("*.json"))) == n0 and e1 == e2)

        import json
        import d20_cue_resolution as d20
        import pipeline
        im0 = np.asarray(Image.open(mc.abspath(ctx.pool.paths[0])).convert("RGB"))
        same_native = np.allclose(d20.chroma_at(im0, None)[0], pipeline.chroma_cue(im0), atol=1e-9)
        d20.PLAN = PLAN
        sys.argv = ["d20_cue_resolution.py", "--ref-study", "T1"]
        d20.main()
        d20t = (paths.RESULTS / "D20" / "table.md").read_text(encoding="utf-8")
        check("D20: native arm = the deployed chroma cue; 3 arms scored at native resolution with statistics",
              same_native and "Statistics from the 128x128 thumbnail" in d20t and d20t.count("| p (image, Holm)") == 1
              and len(d20t.split("Statistics from a 256x256 copy |")[1].split("|")) > 10)
        sys.argv = ["d20_cue_resolution.py", "--final", "--ref-study", "T1", "--ref-arm", "aff_lu"]
        d20.main()
        d20f = (paths.RESULTS / "D20F" / "table.md").read_text(encoding="utf-8")
        check("D20F: selection re-run for each chroma variant, grey clipping reported",
              "Grey px clipped (%)" in d20f and "Statistics from the 128x128 thumbnail" in d20f
              and len(d20f.split("Statistics from a 256x256 copy |")[1].split("|")) > 11)
        t1arms = json.loads((paths.RESULTS / "T1" / "meta.json").read_text(encoding="utf-8"))["arms"]
        v3 = t1arms.get("vit_lu3") or {}
        check("shortlist rule (ViT top 3, Lu's energy picks): re-rank time measured and added to the selector time",
              v3.get("rerank_cpu_ms", 0) > 0 and v3.get("selector_cpu_ms", 0) > v3["rerank_cpu_ms"],
              f"re-rank {v3.get('rerank_cpu_ms', 0):.3f} ms, selector total {v3.get('selector_cpu_ms', 0):.3f} ms")
        import r6_review
        r6_review.ORDER = r6_review.ORDER + ["T1"]
        r6_review.main()
        r6t = (paths.RESULTS / "R6" / "table.md").read_text(encoding="utf-8")
        check("R6 review: every arm of a table against its best arm", "## T1" in r6t and r6t.count("**[best]**") >= 1)
        t14 = json.loads((paths.RESULTS / "T1" / "meta.json").read_text(encoding="utf-8"))
        check("histogram selectors' ms include the histogram itself", t14["arms"]["linear"].get("feature_ms", 0) > 0)

        print("6. export, freeze, G1, G2")
        import torch
        cfg = dict(ablate.REF)
        rows, meta, fitted, CB = ablate.run_seed(ctx, "X", "x", cfg, 0, split="all")
        npz = tmp / "sel_np.npz"
        sv.export_numpy(fitted, CB["protos5"], npz)
        ns = pipeline.NumpySelector(npz)
        t = ctx.pool.thumbs(128)[0]
        with torch.no_grad():
            lt = fitted.model.cpu()(torch.from_numpy(t[None]))[0].numpy()
        ln = ns.logits(t.transpose(1, 2, 0))
        check("numpy export == PyTorch logits", np.allclose(lt, ln, atol=1e-4), f"max diff {np.abs(lt - ln).max():.1e}")
        dec = pipeline.Decolorizer.load(str(npz))
        g = dec(ctx.pool.imgs[0])
        check("exported model runs in pipeline.Decolorizer", g.shape == (256, 256) and 0 <= g.min() and g.max() <= 1)
        import freeze
        sys.argv = ["freeze.py", "--study", "T1", "--arm", "aff_lu", "--lite", "--seeds", "0", "1"]   # the energy method
        freeze.PLAN = PLAN
        freeze.main()
        man = json.loads((paths.FROZEN / "manifest.json").read_text(encoding="utf-8"))
        check("freeze (energy method + RGB-only variant) wrote final_np.npz, lite_np.npz, manifest, FROZEN.md",
              all((paths.FROZEN / f).exists() for f in ("final_np.npz", "lite_np.npz", "manifest.json", "FROZEN.md"))
              and man["method"] == "energy" and man["lite"]["config"]["cues"] == "R,G,B"
              and man["config"]["virtual"] == "lu_brief" and man["test_images_used"] == 0
              and "development_result" in man["lite"] and "epochs" in man["unused_settings"]
              and "not used by this method" in (paths.FROZEN / "FROZEN.md").read_text(encoding="utf-8"))
        fcfg = man["config"]
        dec = pipeline.Decolorizer.load(str(paths.FROZEN / "final_np.npz"))
        lite = pipeline.Decolorizer.load(str(paths.FROZEN / "lite_np.npz"))
        fcues, _, _, _, FCB, _ = ablate.get_codebook(ctx, fcfg, 0, "all")
        same_pick, same_grey = [], []
        for im in ctx.pool.imgs:                    # the deployed pipeline == what the ablations evaluated
            im = np.asarray(im)
            st = mc.cue_maps(im, fcues)
            j = lu_rt.select_from_cues(im, st, FCB["protos"], "brief")
            same_pick.append(dec.select(im) == j)
            same_grey.append(np.allclose(dec(im), np.clip(np.tensordot(FCB["protos"][j], st, 1), 0, 1), atol=1e-12))
        check("frozen pipeline picks the same prototype and makes the same grey as the evaluated arm (every image)",
              all(same_pick) and all(same_grey) and dec.energy and dec.img is None,
              f"{sum(same_pick)}/{len(same_pick)} picks, {sum(same_grey)}/{len(same_grey)} greys")
        check("RGB-only variant runs without the chroma cue; prototype 0 is BT.709",
              lite.cue_names == ["R", "G", "B"] and "CHROMA" in dec.cue_names
              and np.allclose(dec.protos[0, :3], mc.BT709_RGB) and lite(ctx.pool.imgs[0]).shape == (256, 256))
        try:
            freeze.main()
            check("second freeze refused", False)
        except SystemExit:
            check("second freeze refused", True)
        import generalize
        insrc = generalize.g1(ctx, cfg, [0, 1], False)
        check("G1 table: 3 folds", (paths.RESULTS / "G1" / "table.md").exists()
              and len((paths.RESULTS / "G1" / "table.csv").read_text(encoding="utf-8").splitlines()) == 4)
        g1_before = (paths.RESULTS / "G1" / "table.md").read_text(encoding="utf-8")
        generalize.g1(ctx, fcfg, [0, 1], False, "G1F")
        check("G1F: leave-one-source-out for the frozen method, no training, G1 untouched",
              "the frozen method" in (paths.RESULTS / "G1F" / "table.md").read_text(encoding="utf-8")
              and (paths.RESULTS / "G1" / "table.md").read_text(encoding="utf-8") == g1_before)
        generalize.g2(ctx, fcfg, [0, 1], True, False)
        g2t = (paths.RESULTS / "G2" / "table.md").read_text(encoding="utf-8")
        check("G2 table: 3 dev sources + the test set after freezing", "UCM (dev" in g2t and "Kodak-24 (test" in g2t)

        print("7. after-freeze experiments: test sets, D19, D22, S7, downstream, S1/S2, D6, collector")
        rng = np.random.default_rng(5)
        for k in range(4):
            c = synth(rng, 120, 160) if k < 3 else c0            # image 4 = image 1, pixel for pixel
            c0 = c if k == 0 else c0
            (tmp / "data" / "Color250_rgb").mkdir(parents=True, exist_ok=True)
            (tmp / "data" / "Color250" / "images").mkdir(parents=True, exist_ok=True)
            Image.fromarray(c).save(tmp / "data" / "Color250_rgb" / f"{k + 1}.png")
            for j in range(1, 7):
                Image.fromarray((c @ rng.dirichlet(np.ones(3))).astype(np.uint8)).save(tmp / "data" / "Color250" / "images" / f"{k + 1}_{j}.png")
        for name in ("alpha", "beta"):
            c = synth(rng, 100, 140)
            (tmp / "data" / "Cadik_rgb").mkdir(parents=True, exist_ok=True)
            Image.fromarray(c).save(tmp / "data" / "Cadik_rgb" / f"{name}.png")
            d = tmp / "data" / "Cadik" / name
            d.mkdir(parents=True, exist_ok=True)
            for suf in (f"{name}.ppm_CIE_Y.ppm", f"{name}.ppm_Grundland07.ppm", f"{name}Bala04.tif",
                        f"c2g_theta45.0_{name}.ppm", f"{name}_Smith08.ppm", f"{name}Color2Gray_Coloroid.tif",
                        f"{name}_q256.ppm_rasche05_i.ppm"):
                Image.fromarray((c @ rng.dirichlet(np.ones(3))).astype(np.uint8)).save(d / suf)
        import evaluate_test
        evaluate_test.PLAN = PLAN
        sys.argv = ["evaluate_test.py", "--workers", "2"]
        evaluate_test.main()
        tt = (paths.RESULTS / "TEST" / "TEST.md").read_text(encoding="utf-8")
        check("test sets: a table for 3 sets + E1 + E2 + E3, released outputs read",
              all(k in tt for k in ("Test sets -- Color250", "Test sets -- Cadik", "Test sets -- Kodak-24", "## E1", "## E2", "## E3"))
              and "Lu 2014" in tt and "Bala 2004" in tt and "Gooch 2005" in tt)
        check("test sets: the RGB-only variant is scored as a run method beside the frozen method",
              "Proposed, RGB only (frozen) | run" in tt)
        check("test sets: Lu RT (both forms) run; a pixel-identical image counts once in the tests, not in the means",
              "Lu RT (code)" in tt and "Lu RT (brief text)" in tt and "uses the 3 distinct images" in tt
              and "4 = 1" in tt and "Color250 (4 images" in tt)
        import e4_human
        import zipfile
        hd = tmp / "datasets" / "Cadik Dataset"
        hd.mkdir(parents=True)
        cols = {n: sorted(p.name for p in (tmp / "data" / "Cadik" / n).iterdir()) for n in ("alpha", "beta")}
        with zipfile.ZipFile(hd / e4_human.DATA_ZIP, "w") as zd, zipfile.ZipFile(hd / e4_human.RESULTS_ZIP, "w") as zr:
            for exp in e4_human.EXPS:
                pub = {}
                for name, sd in (("alpha", 11), ("beta", 12)):
                    r3 = np.random.default_rng(sd + len(exp))
                    tot = np.zeros((7, 7))
                    for subj in range(1, 6):
                        q = r3.permutation(7)                     # one subject's ranking, with noise
                        M = np.zeros((7, 7), int)
                        for i in range(7):
                            for j in range(i + 1, 7):
                                w = (i, j) if (q[i] < q[j]) != (r3.random() < 0.2) else (j, i)
                                M[w] = 1
                        lines = ['"FILENAME",' + ",".join(f'"{c}"' for c in cols[name])]
                        lines += [f'"{c}",' + ",".join(f'"{v}"' for v in M[i]) for i, c in enumerate(cols[name])]
                        zd.writestr(f"{exp}/{subj:02d}/{name}_pairs.csv", "\n".join(lines) + "\n")
                        meth = [e4_human._method(c, "test") for c in cols[name]]
                        idx = [meth.index(m) for m in e4_human.HUMAN]
                        tot += M[np.ix_(idx, idx)]
                    pub[name] = 1.45 * e4_human.thurstone(tot)
                body = ["image," + ",".join(e4_human.HUMAN)]
                body += [f"image{k + 1}," + ",".join(f"{v:.5g}" for v in pub[n]) for k, n in enumerate(("alpha", "beta"))]
                zr.writestr(f"{exp}.csv", "\n".join(body) + "\n")
        e4_human.PLAN = PLAN
        sys.argv = ["e4_human.py", "--data", str(hd)]
        e4_human.main()
        e4_map = (paths.RESULTS / "E4" / "mapping.csv").read_text(encoding="utf-8")
        check("E4: published rows matched to images from the raw answers; agreement table written",
              (paths.RESULTS / "E4" / "table.md").exists() and e4_map.count("alpha,image1") == 2 and e4_map.count("beta,image2") == 2)
        # ---- fast path, official code of others, pictures
        import equivalence
        import fastpath
        rng12 = np.random.default_rng(12)
        gn = np.repeat(rng12.integers(0, 256, (90, 70, 1), dtype=np.uint8), 3, 2)
        one = gn.copy()
        one[4, 4] = (255, 0, 0)
        odd = [np.asarray(im) for im in ctx.pool.imgs[:8]] + [gn, one, np.zeros((64, 64, 3), np.uint8), np.full((40, 300, 3), 255, np.uint8),
               np.tile(np.uint8([200, 10, 10]), (50, 60, 1)), rng12.integers(0, 256, (333, 517, 3), dtype=np.uint8),
               rng12.integers(0, 256, (5, 3, 3), dtype=np.uint8), rng12.integers(0, 9, (200, 200, 3), dtype=np.uint8)]
        keep_cbrt, res = fastpath.CBRT, []
        for f in (np.cbrt, fastpath._cbrt):                  # both cube-root routes, whichever this machine prefers
            fastpath.CBRT = f
            res += [x for im in odd for x in equivalence.compare(im, equivalence.files())]
        fastpath.CBRT = keep_cbrt
        check("fast path: same prototype and same grey (<= 1e-9) on pictures, noise, grey, flat, one-colour and tiny images",
              all(x[1] for x in res) and max(x[2] for x in res) <= 1e-9, f"{len(res)} comparisons, largest difference {max(x[2] for x in res):.1e}")
        fd = pipeline.Decolorizer.load(str(paths.FROZEN / "final_np.npz"), fast=True)
        rd = pipeline.Decolorizer.load(str(paths.FROZEN / "final_np.npz"))
        ims = [np.asarray(im) for im in ctx.pool.imgs]
        check("fast path inside pipeline.Decolorizer: same outputs and same switch count; smoothing falls back to the original code",
              all(np.abs(fd(im) - rd(im)).max() <= 1e-9 for im in ims) and fd.smoother.switches == rd.smoother.switches
              and pipeline.Decolorizer.load(str(paths.FROZEN / "final_np.npz"), fast=True, smoother=pipeline.TemporalSmoother("ema")).fast is None)
        equivalence.PLAN = PLAN
        res = [equivalence.compare(im, [equivalence.LU])[0] for im in odd]
        import subprocess                           # pi_power_bench pins threads before numpy loads: its own process
        fz_ = [str(paths.FROZEN / f) for f in ("final_np.npz", "lite_np.npz")]
        np.save(tmp / "one.npy", np.asarray(ctx.pool.imgs[1]))
        pw_ = subprocess.run([sys.executable, "-c", "import sys, pi_power_bench as b, numpy as np; im = np.load(sys.argv[3]); g = lambda m: b.get_method(m, *sys.argv[1:3])[0](im); "
                              "sys.exit(0 if all(np.abs(g(m + '_fast') - g(m)).max() <= 1e-9 for m in ('ours', 'ours_lite')) else 1)", *fz_, str(tmp / "one.npy")],
                             cwd=str(Path(__file__).resolve().parent), capture_output=True, text=True)
        pw_err, pw_ = pw_.stderr[-300:], pw_.returncode == 0
        check("Lu RT through the same fast code: its own choice and grey on the same odd images; power bench uses the frozen files and the fast path",
              all(x[1] for x in res) and max(x[2] for x in res) <= 1e-9 and pw_, f"largest difference {max(x[2] for x in res):.1e}, other choice on {[k for k, x in enumerate(res) if not x[1]]}, power bench {pw_} {pw_err}")
        sys.argv = ["equivalence.py", "--lu", "--workers", "2"]
        try:
            equivalence.main()
        except SystemExit as e:
            check("equivalence.py --lu: own table, EQUIV untouched", e.code == 0 and "**PASSED**" in (paths.RESULTS / "EQUIV_LU" / "table.md").read_text(encoding="utf-8")
                  and not (paths.RESULTS / "EQUIV" / "table.md").exists())
        sys.argv = ["equivalence.py", "--workers", "2"]
        try:
            equivalence.main()
        except SystemExit as e:
            check("equivalence.py: every group compared, rule passed, exit code 0", e.code == 0
                  and "**PASSED**" in (paths.RESULTS / "EQUIV" / "table.md").read_text(encoding="utf-8"))
        # stand-ins with the same files, names and shapes as the official downloads (their code is not run here)
        import external_methods as xm
        ext = tmp / "external"
        gd_ = ext / "High-Fidelity Image Decolorization" / "High-Fidelity Image Decolorization" / "src"      # any folder names
        gd_.mkdir(parents=True)
        (gd_ / "main_decolorization.py").write_text(
            "import numpy as np\ndef gpep_decolorization_copd(img):\n    assert img.dtype == np.uint8\n    return img[:, :, 2].copy()\n", encoding="utf-8")
        dn_ = ext / "whatever" / "Decolorization-main"
        (dn_ / "models").mkdir(parents=True)
        (dn_ / "dataloader").mkdir()
        (ext / "other project" / "models").mkdir(parents=True)                   # another project's network.py must not be taken
        (ext / "other project" / "models" / "network.py").write_text("raise RuntimeError('wrong file')\n", encoding="utf-8")
        (dn_ / "models" / "network.py").write_text("""import torch, torch.nn as nn
class VGG19(nn.Module):
    def load_model(self, f): torch.load(f)
class Encoder(nn.Module):
    def __init__(s, dim, sty, obj):
        super().__init__(); v = VGG19(); v.load_model('/seunghyun/vgg19-dcbb9e9d.pth'); s.p = nn.Parameter(torch.zeros(1)); s.dim, s.obj = dim, obj
    def forward(s, x):
        assert x.shape[1:] == (1, 512, 512); return torch.zeros(1, s.dim), None, torch.eye(s.obj)[2:3]
class RGB2GRAY(nn.Module):
    def __init__(s, dim):
        super().__init__(); s.q = nn.Parameter(torch.zeros(1))
    def forward(s, x, src, prox, gray, ori_img=None):
        assert x.shape == (1, 3, 512, 512) and prox.shape[0] == 1
        return ori_img.mean(1, keepdim=True) * prox.argmax(1).float() / 16, None
""", encoding="utf-8")
        tdir_ = ext / "weights from Drive"
        tdir_.mkdir(parents=True)
        torch.save({"state_dict": {"module.p": torch.zeros(1)}, "state_dict_loss": {"proxies": torch.eye(16, 512)}}, tdir_ / "step1.pth.tar")
        old_roots, xm.roots = xm.roots, lambda: [ext]
        check("official-code wrappers: missing weights are named, not guessed", any("step2_best" in m for m in xm.missing("dcn_a")))
        torch.save({"state_dict": {"module.q": torch.zeros(1)}}, tdir_ / "step2_best.pth.tar")
        im = np.asarray(ctx.pool.imgs[0])
        ga, gb, gc = (xm.DeColorfulNet(k, "cpu") for k in ("dcn_a", "dcn_b", "dcn_c"))
        want = lambda st: np.floor(im.mean(2) / 255 * (st * 4 + 2) / 16 * 255 + 1e-3) / 255
        check("official-code wrappers: BGR order for GPEP/COPD; style x 4 + the classifier's object class picks the proxy; native size",
              np.array_equal(xm.get("gpep_copd")(im), im[:, :, 0] / 255.0) and ga.net is gb.net
              and all(np.abs(f(im) - want(st)).max() <= 1 / 255 + 1e-9 for f, st in ((ga, 0), (gc, 1), (gb, 3))) and ga.last_object == "building")
        xm.export()
        xm.roots = old_roots
        (paths.RESULTS / "TEST" / "marker.txt").write_text("phase B")
        sys.argv = ["evaluate_test.py", "--workers", "2"]
        evaluate_test.main()
        t2 = (paths.RESULTS / "TEST" / "TEST.md").read_text(encoding="utf-8")
        check("adding methods: Phase B's folder kept, four new rows per set, every old number unchanged",
              (paths.RESULTS / "TEST_phaseB" / "marker.txt").exists() and t2.count("| GPEP/COPD 2026 | official code |") == 3
              and "## Which method has rows on which set" in t2 and "| Lu 2014 | authors' released pictures | — | 4 | not released | not released |" in t2
              and t2.count("(expert B) | official code |") == 3 and "| NO |" not in t2 and t2.count("| contrast metrics |") == 3)
        import test_diagnostics
        test_diagnostics.PLAN = PLAN
        sys.argv = ["test_diagnostics.py", "--workers", "2"]
        test_diagnostics.main()
        td_ = (paths.RESULTS / "TESTDIAG" / "table.md").read_text(encoding="utf-8")
        import csv as csv_
        with open(paths.RESULTS / "TESTDIAG" / "cap10_per_image.csv", encoding="utf-8") as fh_:
            c10 = list(csv_.DictReader(fh_))
        fz0 = {r_["image"]: float(r_["E"]) for r_ in c10 if r_["arm"] == "frozen" and r_["seed"] == "0" and r_["set"] == "Color250"}
        with open(paths.RESULTS / "TEST" / "per_image_Color250.csv", encoding="utf-8") as fh_:
            t0_ = {r_["image"]: float(r_["E"]) for r_ in csv_.DictReader(fh_) if r_["method"] == "Proposed (frozen) s0"}
        check("cap of 10 %: the frozen row equals the test-set table, the cap never clips more", len(fz0) > 0 and all(abs(fz0[k_] - t0_[k_]) < 1e-9 for k_ in fz0)
              and "at most 10 % clipped" in td_ and test_diagnostics.CAP == 0.10)
        check("test-set diagnostics: clipped share per set and variant, shared photos named", td_.count("| Proposed (R, G, B, Chroma) |") == 3
              and td_.count("| RGB-only variant |") == 3 and "The same photo in two test sets" in td_)
        import qualitative
        qualitative.PLAN = PLAN
        q_ = qualitative.choose({f"i{k:02d}": k for k in range(11)})
        check("picture rule: 90th, 50th, 10th percentile and the worst by position", [k for _, k in q_] == ["i09", "i05", "i01", "i00"])
        ablate.STUDIES["T2"] = ("test", [(f"cv {ablate.R}", {"virtual": "lu_brief"}), ("af", {"constraint": "affine", "virtual": "lu_brief"})])
        ablate.run_study("T2", [0], W, ctx=ctx)
        qualitative.ABLATIONS = [("weights", "T2", [(f"cv {ablate.R}", "Convex"), ("af", "Affine")])]
        for s_ in evaluate_test.SETS:                        # invented NIQE/BRISQUE columns, only to run the diagnostic
            f = paths.RESULTS / "TEST" / f"per_image_{s_}.csv"
            rr = qualitative.read_csv(f)
            mc.write_rows(f, [dict(x, NIQE=4.0, BRISQUE=float(rng12.random())) for x in rr])
        sys.argv = ["qualitative.py", "--workers", "2"]
        qualitative.main()
        qd = paths.RESULTS / "QUAL"
        qt = (qd / "table.md").read_text(encoding="utf-8")
        check("pictures: gallery with an index, rule-chosen figures, redrawn ablations give the stored E, BRISQUE diagnostic",
              all((qd / f).exists() for f in ("gallery/index.html", "fig_section6_Color250.png", "fig_failures_Kodak-24.png", "fig_ablation_weights.png", "fig_brisque.png"))
              and len(list((qd / "gallery" / "sheets").glob("*.jpg"))) == 7 and "8 of 8 pictures give the stored E" in qt)
        import cv2
        clip = tmp / "clip.mp4"
        vw = cv2.VideoWriter(str(clip), cv2.VideoWriter_fourcc(*"mp4v"), 30, (320, 180))
        for k in range(40):
            vw.write(cv2.cvtColor(synth(rng, 180, 320), cv2.COLOR_RGB2BGR))
        vw.release()
        import video_runtime as vr
        vr.d19(str(clip))
        vr.s7(size=128, images="data/Color250_rgb")
        vr.d22()
        ok = all((paths.RESULTS / st / "table.md").exists() for st in ("D19", "S7", "D22"))
        d22t = (paths.RESULTS / "D22" / "table.md").read_text(encoding="utf-8")
        s7t = (paths.RESULTS / "S7" / "table.md").read_text(encoding="utf-8")
        d19t = (paths.RESULTS / "D19" / "table.md").read_text(encoding="utf-8")
        check("D19 (smoothing on Lu's energies), S7 (energy selection stage), D22 ('not applicable') written", ok
              and "not applicable" in d22t and "Selection (Lu's energy" in s7t and "Thumbnail" not in s7t
              and "EMA on Lu's energies" in d19t)
        import make_scene_clip
        sc_ = tmp / "data" / "clips" / "scene.mp4"
        nf = make_scene_clip.make(sc_, n=6, frames=20, fade=5, size=(320, 180))
        fnd = make_scene_clip.find_changes(sc_)[0]
        rc_ = tmp / "data" / "clips" / "rec.mp4"
        make_scene_clip.recorded(sc_, rc_, make_scene_clip.parse_changes("0.7,1.3-1.5"), 160)
        rj = json.loads(rc_.with_suffix(".json").read_text(encoding="utf-8"))["changes"]
        hits = [any(a - 0.1 <= c / 30 <= b + 0.1 for a, b in fnd) for c in (20, 40, 60, 100)]
        rec_ok = all(hits) and [(c["frame"], c["settled_from"], c["kind"]) for c in rj] == [(21, 21, "cut"), (39, 45, "turn")]
        vr.d19s([("Scene clip", str(sc_), str(sc_.with_suffix(".json"))), ("Demo clip", str(clip), None)])
        d19s = (paths.RESULTS / "D19S" / "table.md").read_text(encoding="utf-8")
        ch_ = json.loads(sc_.with_suffix(".json").read_text(encoding="utf-8"))
        check("scene clip from development images with its cuts recorded; D19S: 7 rules on both clips",
              nf == 120 and rec_ok and [c["frame"] for c in ch_["changes"]] == [20, 40, 60, 80, 100] and ch_["changes"][3]["kind"] == "fade"
              and all(mc.source_of(p) == "DIV2K" for p in ch_["scenes"]) and d19s.count("| Scene clip |") == 7 and d19s.count("| Demo clip |") == 7)
        here = Path(__file__).resolve().parent
        bp = subprocess.run([sys.executable, str(here / "bench_pipeline.py"), "--images", str(tmp / "data" / "Color250_rgb"), "--model",
                    str(paths.FROZEN / "final_np.npz"), "--model-lite", str(paths.FROZEN / "lite_np.npz"),
                    "--methods", "bt709,lu_rt_brief,ours,ours_lite,ours_f32,ours_fast,ours_lite_fast", "--sizes", "64", "--n", "3",
                    "--warmup", "1", "--label", "test", "--out", str(tmp / "bench_check.csv")],
                   cwd=str(here), capture_output=True, text=True)
        print(bp.stdout[-1500:], bp.stderr[-1500:])
        bc = (tmp / "bench_check.csv").read_text(encoding="utf-8") if (tmp / "bench_check.csv").exists() else ""
        check("timing (bench_pipeline.py): frozen method, RGB-only variant and float32 run, with the energy stages",
              all(f"test,{m},64,1,total" in bc for m in ("ours", "ours_lite", "ours_f32", "ours_fast", "ours_lite_fast"))
              and "test,ours,64,1,selector" in bc and "test,ours,64,1,cue_bank" in bc)
        import downstream
        import torch.nn as nn
        downstream.build = lambda name, n: nn.Sequential(nn.Conv2d(3, 8, 3, 2), nn.ReLU(), nn.AdaptiveAvgPool2d(1),
                                                         nn.Flatten(), nn.Linear(8, n))
        import json as _json
        import os
        import build_splits
        dev_set = {os.path.normpath(str(tmp / p.replace("\\", "/"))) for p in pool_list}
        leak = 0
        for sd in (0, 1):                          # the same function and file format as the real splits
            sp = build_splits.downstream_split(str(tmp / "data" / "UCM" / "Images"), dev_set, sd)
            for part in ("train", "val", "test"):
                sp[part] = [[os.path.relpath(f, tmp).replace(os.sep, "\\"), c] for f, c in sp[part]]
            leak += sum(os.path.normpath(str(tmp / f.replace("\\", "/"))) in dev_set for part in ("val", "test") for f, _ in sp[part])
            with open(paths.SPLITS / f"downstream_UCM_s{sd}.json", "w", encoding="utf-8") as fh:
                _json.dump(sp, fh, indent=0)
        check("downstream splits (build_splits format with 'classes' and 'seed'): no development image in val/test", leak == 0)
        downstream.PLAN = PLAN
        sys.argv = ["downstream.py", "--datasets", "UCM", "--methods", "bt709", "proposed", "cv2decolor", "lu_rt",
                    "--classifiers", "mnv3l", "--seeds", "0", "1", "--epochs", "2", "--workers", "2"]
        downstream.main()
        dt = (paths.RESULTS / "DOWNSTREAM" / "table.md").read_text(encoding="utf-8")
        check("downstream: test accuracy at best-val epoch, paired t + Holm + McNemar", "| UCM | MobileNetV3-Large |" in dt)
        import downstream_posthoc as dp
        dp.PLAN = PLAN
        for extra in ([], ["--few", "2"]):
            sys.argv = ["downstream_posthoc.py", "--datasets", "UCM", "--classifiers", "mnv3l",
                        "--seeds", "0", "1", "--epochs", "2", "--workers", "2"] + extra
            dp.main()
        pt = (paths.RESULTS / "DOWNSTREAM_POSTHOC" / "table.md").read_text(encoding="utf-8")
        cj = json.loads((paths.RESULTS / "DOWNSTREAM_POSTHOC" / "choices.json").read_text(encoding="utf-8"))
        it = [("p", k % 2, "train") for k in range(20)] + [("v", 0, "val"), ("t", 1, "test")]
        fi = dp.few_items(it, 3, 0)
        check("few training pictures: 3 per class kept, validation and test untouched, fixed by the seed",
              [sum(1 for x in fi if x[1] == c and x[2] == "train") for c in (0, 1)] == [3, 3] and fi[-2:] == it[-2:]
              and fi == dp.few_items(it, 3, 0) and fi != dp.few_items(it, 3, 1))
        ra = {0: {"test_images": ["a", "b"], "test_correct": [1, 0]}, 1: {"test_images": ["b", "c"], "test_correct": [1, 1]}}
        rb = {0: {"test_images": ["a", "b"], "test_correct": [0, 0]}, 1: {"test_images": ["b", "c"], "test_correct": [0, 1]}}
        import stats_tools
        check("per-picture test counts a picture once however many seeds saw it; a p value is never printed as 0",
              downstream.picture_p(ra, rb)[1] == 3 and np.isclose(downstream.picture_p(ra, rb)[0], stats_tools.wilcoxon_p([1.0, 0.5, 0.0]))
              and stats_tools.fmt_p(0.0) == "< 1e-300" and "McNemar p" not in dt and "p per picture (Holm)" in dt)
        check("downstream diagnostics: four arms against the frozen method and BT.709; the fixed prototype comes from training pictures; main recognition runs untouched",
              sum(l.startswith("| UCM |") and "MobileNetV3-Large" in l for l in pt.splitlines()) == 4
              and sum(l.startswith("| UCM-2 |") for l in pt.splitlines()) == 4 and "Lu RT (brief text)" in pt and cj["UCM/fixed/s0"]["share_of_training_pictures_pct"] > 0
              and (paths.RESULTS / "DOWNSTREAM" / "table.md").read_text(encoding="utf-8") == dt)
        lv = subprocess.run([sys.executable, str(here / "live_demo.py"), "--cam", f"file:{clip}", "--weights", str(paths.FROZEN / "final_np.npz"),
                             "--headless", "--frames", "12", "--proc", "160", "--mode", "3"], cwd=str(here), capture_output=True, text=True)
        l4 = subprocess.run([sys.executable, str(here / "live_demo.py"), "--cam", f"file:{clip}", "--weights", str(paths.FROZEN / "final_np.npz"),
                             "--headless", "--frames", "3", "--proc", "160", "--mode", "4", "--smooth", "hysteresis"], cwd=str(here), capture_output=True, text=True)
        check("live demo on a clip: frozen file through the fast path; mode 4 with smoothing on the original code",
              lv.returncode == 0 and "fast path" in lv.stdout and l4.returncode == 0 and "reference path" in l4.stdout, (lv.stderr + l4.stderr)[-300:])
        ly = subprocess.run([sys.executable, "-c", """
import sys
sys.argv = ["x"]
import live_demo as L
import numpy as np
f = np.full((90, 160, 3), 123, np.uint8)
g = np.full((36, 64), 123, np.uint8)
it = [("input", f, ("Input", "a", "b"))] + [(k, g, (k, "ms", "w")) for k in ("bt709", "ours", "rival")]
gr = ([np.full((36, 64), 123 / 255.0)] * 96, 77, ("all", "ms"))
ok = True
for lay in ("screen", "row", "grid"):
    for n in (2, 3, 4):
        v, c = L.compose(it[:n], None, f, lay, (1280, 720), 200, 0)
        w, h = c["ours" if n > 2 else "bt709"].shape[1::-1]
        whole = int((v == 123).all(2).sum())                       # grey picture area; the text has other colours
        ok &= len({x.shape for x in c.values()}) == 1 and 0 <= whole - n * w * h < 60       # a few smoothed text pixels may share the value
    v, c = L.compose(it[:1] + it[2:], gr, f, lay, (1280, 720), 200, 0)
    ok &= c["grid"].shape[0] <= v.shape[0] and (c["grid"][:, :, 2] == 255).any()
    top = c["grid"][2]                                             # first pixel lines of the first row are picture, not text
    ok &= bool((top == 123).all(1).mean() > 0.9)
    y, x = [int(q[0]) for q in np.where((v[:, :, 2] == 255) & (v[:, :, 1] == 215) & (v[:, :, 0] == 0))]
    ok &= y > L.head_h(0.75)
sys.exit(0 if ok else 1)
"""], cwd=str(here), capture_output=True, text=True)
        check("live demo: text above the pictures, every picture whole and of one size, first row of prototypes visible", ly.returncode == 0, ly.stderr[-300:])
        import oracle_study, theory_stats
        oracle_study.PLAN = theory_stats.PLAN = PLAN
        sys.argv = ["oracle_study.py", "--n", "6"]
        oracle_study.main()
        sys.argv = ["theory_stats.py", "--n", "6"]
        ablate.REF.update(epochs=3, K=6)
        theory_stats.main()
        check("D6, S1 tables written (S2 needs the REF study, reported if absent)",
              (paths.RESULTS / "D6" / "table.md").exists() and (paths.RESULTS / "S1" / "table.md").exists())
        tdir = paths.ensure(paths.RESULTS / "timing")      # bench_pipeline.py's CSV format (2 rows)
        (tdir / "bench_test_1t_x.csv").write_text(
            "label,method,size,threads,stage,n,median_ms,p95_ms,mean_ms,sd_ms,min_ms,max_ms,fps_at_median,"
            "drift_last_vs_first_quarter,throttle_flag\n"
            "test,lu_rt,256,1,total,200,4.25,4.5,4.3,0.1,4.1,5.0,235.3,0.01,False\n"
            "test,ours,256,1,cues,200,1.0,1.1,1.0,0.1,0.9,1.5,1000.0,0.0,False\n", encoding="utf-8")
        (tdir / "bench_test_1t_w.csv").write_text((tdir / "bench_test_1t_x.csv").read_text(encoding="utf-8").replace("4.25", "9.99"), encoding="utf-8")   # an older session
        dc = [subprocess.run([sys.executable, "-c", f"import sys, pathlib, paths; paths.RESULTS = pathlib.Path(sys.argv.pop(1)); paths.FROZEN = pathlib.Path(sys.argv.pop(1)); "
                              f"paths.ROOT = pathlib.Path(sys.argv.pop(1)); import device_check as d; sys.exit(0 if d.main() else 1)",
                              str(paths.RESULTS), str(paths.FROZEN), str(tmp)] + x, cwd=str(here), capture_output=True, text=True)
              for x in (["--write", "--label", "pc"], ["--label", "laptop"])]
        import paper_tables
        paper_tables.main()
        pr = (paths.RESULTS / "ALL_TABLES.md").read_text(encoding="utf-8")
        check("ALL_TABLES.md compiled from the tables (status list + every finished table)",
              "| G1 -- Leave-one-source-out | done" in pr and "Test sets -- Color250" in pr and "MISSING" in pr
              and "## E4 -- Metric validity against people" in pr and "Mean Kendall tau" in pr)
        check("timing CSVs copied into the timing table (whole-frame rows only)",
              "| bench_test_1t_x.csv | test | 1 | lu_rt | 256 | 4.25 | 4.50 | 235.3 |" in pr and "| ours | 256 | 1.00" not in pr)
        check("only the newest timing session per label is shown, the older one is named", "9.99" not in pr and "not shown: bench_test_1t_w.csv" in pr)
        dv_ = paths.RESULTS / "DEVICES" / "table.md"
        check("device check: reference written, second run gives the same output; device table compiled into ALL_TABLES.md",
              [x.returncode for x in dc] == [0, 0] and "SAME OUTPUT AS THE PC" in dc[1].stdout and dv_.exists() and "| Laptop |" in dv_.read_text(encoding="utf-8")
              and "## Devices --" in pr, (dc[0].stderr + dc[1].stderr)[-400:])
    finally:
        import os
        if os.environ.get("M2_KEEP"):
            print(f"kept {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    n_ok = sum(ok for _, ok in RESULTS)
    print(f"\n{n_ok}/{len(RESULTS)} checks passed")
    sys.exit(0 if n_ok == len(RESULTS) else 1)


if __name__ == "__main__":
    main()
