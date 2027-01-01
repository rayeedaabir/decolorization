"""video_runtime.py -- temporal smoothing (D19, D19S) and the cost of each stage (S7).

  --study D19   temporal smoothing on the fixed demo clip: every frame decolorized with each
                smoothing rule; switch rate per 100 frames, mean E per frame (full metric),
                added ms per frame. Visible flicker is judged by eye from the videos written
                with live_demo.py --smooth (this script reports the numbers).
  --study D19S  smoothing on a clip WITH scene changes (make_scene_clip.py) and again on
                the demo clip, with hysteresis margins in energy units: switches inside scenes
                (flicker) and after cuts, frames until a rule follows a cut, E lost after cuts.
  --study D22   selector runtime and precision: PyTorch eager FP32 (reference), TorchScript,
                numpy (what the Pi runs), ONNX Runtime FP32 / FP16 / INT8 (dynamic); median ms
                for one thumbnail on ONE CPU thread, model size, choice agreement with FP32 and
                E change on the dev held-out images of seed 0. Needs: pip install onnx onnxruntime
                (and onnxconverter-common for FP16). TFLite is not attempted (no TF toolchain).
  --study S7    profile at 256x256, one thread: per stage median / p95 ms, peak memory
                (tracemalloc), buffer sizes and multiply-accumulates (counted analytically).

    python src/video_runtime.py --study D19 --clip data\\clips\\demo_clip_640.mp4
    python src/video_runtime.py --study D22
    python src/video_runtime.py --study S7
Writes results/<study>/table.csv and table.md.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(["x", "--workers", "1"])          # one thread: timings as on a device

import argparse                                   # noqa: E402
import json                                       # noqa: E402
import os                                         # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import pipeline                                   # noqa: E402
from fast_metrics import ContrastScorer           # noqa: E402


def manifest():
    f = paths.FROZEN / "manifest.json"
    if not f.exists():
        raise SystemExit("no frozen model -- run freeze.py first")
    return json.loads(f.read_text(encoding="utf-8"))


def timed(fn, n=200, warm=20):
    for _ in range(warm):
        fn()
    t = []
    for _ in range(n):
        t0 = time.perf_counter_ns()
        fn()
        t.append((time.perf_counter_ns() - t0) / 1e6)
    return float(np.median(t)), float(np.percentile(t, 95))


# ---------------------------------------------------------------------------- D19
def d19(clip, proc=256):
    import cv2
    npz = str(paths.FROZEN / "final_np.npz")
    cap = cv2.VideoCapture(clip)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
        h = max(8, round(proc * f.shape[0] / f.shape[1]))
        frames.append(cv2.resize(f, (proc, h), interpolation=cv2.INTER_AREA))
    if not frames:
        raise SystemExit(f"no frames in {clip}")
    energy = manifest().get("method") == "energy"
    what = "Lu's energies" if energy else "logits"
    rules = [("None (reference)", "none", {}), (f"EMA on {what} (alpha = 0.5)", "ema", {"alpha": 0.5}),
             (f"EMA on {what} (alpha = 0.8)", "ema", {"alpha": 0.8}),
             ("Hysteresis (switch only if the new winner leads by > 10 % of the frame's score range)",
              "hysteresis", {"margin": 0.1, "relative": True}) if energy else
             ("Hysteresis (switch only if margin > 0.5)", "hysteresis", {"margin": 0.5})]
    scorers = [ContrastScorer(f / 255.0) for f in frames]
    rows = []
    for name, mode, kw in rules:
        sm = pipeline.TemporalSmoother(mode, **kw)
        dec = pipeline.Decolorizer.load(npz, smoother=sm)
        E, added = [], []
        for f, sc in zip(frames, scorers):
            cu = dec.cues(f)
            lg = dec.selector.scores(f, cu, dec.w) if energy else dec.selector.logits(pipeline.thumbnail(f, dec.img))
            t0 = time.perf_counter_ns()
            j = sm(lg)
            added.append((time.perf_counter_ns() - t0) / 1e6)
            E.append(sc.E(pipeline.fuse(cu, dec.w[j])))
        rows.append({"smoothing": name, "frames": len(frames), "switches_per_100": sm.switch_rate,
                     "mean_E_per_frame": float(np.mean(E)), "added_ms": float(np.median(added)),
                     "visible_flicker": "judge by eye (live_demo.py --smooth ... --record)"})
    write("D19", "Temporal smoothing on the fixed clip", rows,
          f"video_runtime.py; {len(frames)} frames of {os.path.basename(clip)} at {proc} px wide; frozen model; "
          f"E = full metric per frame. Added ms = median time of the smoothing step alone.")


# ---------------------------------------------------------------------------- D19S
AFTER = 15                        # frames after a change that count as "after the change" (0.5 s)
RULES_S = [("None (reference)", "none", {}), ("EMA, alpha = 0.5", "ema", {"alpha": 0.5}), ("EMA, alpha = 0.8", "ema", {"alpha": 0.8}),
           ("Hysteresis, lead > 10 % of the frame's score range (D19's rule)", "hysteresis", {"margin": 0.1, "relative": True}),
           ("Hysteresis, lead > 0.025", "hysteresis", {"margin": 0.025}), ("Hysteresis, lead > 0.05", "hysteresis", {"margin": 0.05}),
           ("Hysteresis, lead > 0.1", "hysteresis", {"margin": 0.1})]          # fixed before the run


def d19s(clips, proc=256):
    """clips: [(label, file, json with the scene changes or None)]"""
    import cv2
    dec = pipeline.Decolorizer.load(str(paths.FROZEN / "final_np.npz"))
    if not dec.energy:
        raise SystemExit("D19S needs the frozen energy method")
    rows, facts = [], []
    for label, clip, side in clips:
        cap, S, E = cv2.VideoCapture(clip), [], []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            f = cv2.resize(f, (proc, max(8, round(proc * f.shape[0] / f.shape[1]))), interpolation=cv2.INTER_AREA)
            cu = dec.cues(f)
            S.append(dec.selector.scores(f, cu, dec.w))
            E.append((ContrastScorer(f / 255.0), cu, {}))
        if not S:
            raise SystemExit(f"no frames in {clip}")
        n = len(S)
        ch = json.loads(open(side, encoding="utf-8").read())["changes"] if side else []
        at = [c["settled_from"] for c in ch if c["settled_from"] < n]
        moving = np.zeros(n, bool)                      # frames of a change and the AFTER frames that follow it
        for c in ch:
            moving[c["frame"]:c["settled_from"] + AFTER] = True

        def e_of(k, j):
            sc, cu, memo = E[k]
            if j not in memo:
                memo[j] = sc.E(pipeline.fuse(cu, dec.w[j]))
            return memo[j]
        top = np.sort(np.array(S), 1)
        fin = np.where(np.isfinite(top), top, np.nan)
        facts.append({"clip": label, "frames": n, "scene_changes": len(ch), "winner_lead_median": float(np.nanmedian(fin[:, -1] - fin[:, -2])),
                      "score_range_median": float(np.nanmedian(np.nanmax(fin, 1) - np.nanmin(fin, 1)))})
        base = None
        for name, mode, kw in RULES_S:
            sm = pipeline.TemporalSmoother(mode, **kw)
            pick = np.array([sm(x) for x in S])
            if base is None:
                base = pick
            sw = np.flatnonzero(np.diff(pick)) + 1
            ef = np.array([e_of(k, j) for k, j in enumerate(pick)])
            e0 = np.array([e_of(k, j) for k, j in enumerate(base)])
            lag, never, needed = [], 0, 0
            for q, a in enumerate(at):
                b = min([c["frame"] for c in ch if c["frame"] > a] + [n])      # end of this scene
                old = pick[max(0, ch[q]["frame"] - 1)]
                if np.all(base[a:b] == old):
                    continue                                                   # nothing to follow
                needed += 1
                hit = np.flatnonzero(pick[a:b] == base[a:b])
                if len(hit):
                    lag.append(int(hit[0]))
                else:
                    never += 1
            after = np.zeros(n, bool)
            for a in at:
                after[a:a + AFTER] = True
            r = {"clip": label, "smoothing": name, "switches_per_100_frames": 100 * len(sw) / max(1, n - 1),
                 "switches_inside_scenes_per_100": 100 * float(np.sum(~moving[sw])) / max(1, int(np.sum(~moving))), "mean_E": float(ef.mean())}
            if at:
                r.update(changes_that_need_a_new_choice=needed, frames_until_followed_median=float(np.median(lag)) if lag else None,
                         frames_until_followed_max=max(lag) if lag else None, never_followed=never,
                         E_change_in_the_first_half_second=float((ef - e0)[after].mean()))
            rows.append(r)
    note = (f"video_runtime.py; frozen model at {proc} px wide; E = full metric per frame. 'Inside scenes' leaves out each change and the {AFTER} frames after it. "
            f"'Followed' = the rule's choice equals the unsmoothed choice of the same frame. The scene clip is synthetic (make_scene_clip.py: development images, "
            "pan and zoom, added noise and exposure drift). " + " ".join(
                f"{f['clip']}: {f['frames']} frames, {f['scene_changes']} scene changes; the winner leads the runner-up by {f['winner_lead_median']:.3g} (median) while a frame's "
                f"scores span {f['score_range_median']:.3g} (median)." for f in facts))
    write("D19S", "Temporal smoothing on a clip with scene changes", rows, note)
    mc.write_rows(paths.results_dir("D19S") / "facts.csv", facts)


# ---------------------------------------------------------------------------- D22
def d22():
    man = manifest()
    if man.get("method") == "energy":
        write("D22", "Selector runtime and precision", [{"runtime": "not applicable",
              "note": "the frozen method selects with Lu's energy: there is no neural network to convert "
                      "(ONNX / FP16 / INT8); its selection time is in S7 and the timing tables"}],
              "video_runtime.py; nothing measured.")
        return
    import torch
    import ablate
    import selectors_v2 as sv
    ck = torch.load(paths.ROOT / man["seeds"]["0"]["pt"], map_location="cpu", weights_only=False)
    cfg = ck["cfg"]
    cb = np.load(paths.ROOT / man["seeds"]["0"]["codebook"], allow_pickle=True)
    model = sv.build_model(cfg, len(cb["protos"]))
    model.load_state_dict(ck["state_dict"])
    model.eval()
    ctx = ablate.Context(1)
    tr, te = mc.dev_split(ctx.pool.src, 0)
    X = ctx.pool.thumbs(cfg["thumb"])[te]
    x1 = torch.from_numpy(X[:1])
    with torch.no_grad():
        ref = model(torch.from_numpy(X)).numpy()
    ref_pred = ref.argmax(1)
    cues = mc.parse_cues(cfg["cues"])
    S = mc.score_protos(ctx.pool, cues, cb["protos"], te, te, 1, "D22 scoring")
    e_ref = S["E"][te, ref_pred]
    rows = []

    def add(name, fn_batch, fn_one, size_mb):
        try:
            pred = fn_batch(X).argmax(1)
            ms, p95 = timed(fn_one)
            rows.append({"runtime": name, "selector_ms": ms, "selector_ms_p95": p95, "model_MB": size_mb,
                         "dE_vs_fp32": float(np.mean(S["E"][te, pred] - e_ref)),
                         "choice_agreement_pct": float(np.mean(pred == ref_pred) * 100)})
        except Exception as e:
            rows.append({"runtime": name, "note": f"not run: {type(e).__name__}: {str(e)[:120]}"})

    tmp = paths.ensure(paths.RESULTS / "D22" / "models")
    pt = tmp / "fp32.pt"
    torch.save(model.state_dict(), pt)
    with torch.no_grad():
        add("PyTorch eager FP32 (reference)", lambda X: model(torch.from_numpy(X)).numpy(),
            lambda: model(x1), os.path.getsize(pt) / 1e6)
        ts = torch.jit.trace(model, x1)
        tsf = tmp / "model.ts"
        ts.save(str(tsf))
        add("TorchScript FP32", lambda X: ts(torch.from_numpy(X)).numpy(), lambda: ts(x1), os.path.getsize(tsf) / 1e6)
        import copy
        m16 = copy.deepcopy(model).half()
        f16p = tmp / "fp16.pt"
        torch.save(m16.state_dict(), f16p)
        x1h = x1.half()
        add("PyTorch FP16 (CPU)", lambda X: m16(torch.from_numpy(X).half()).float().numpy(),
            lambda: m16(x1h), os.path.getsize(f16p) / 1e6)
    ns = pipeline.NumpySelector(paths.ROOT / man["seeds"]["0"]["npz"])
    xn = X[0].transpose(1, 2, 0)
    add("numpy FP32 (Raspberry Pi path)", lambda X: np.stack([ns.logits(x.transpose(1, 2, 0)) for x in X]),
        lambda: ns.logits(xn), os.path.getsize(paths.ROOT / man["seeds"]["0"]["npz"]) / 1e6)
    try:
        import onnxruntime as ort
        onx = tmp / "fp32.onnx"
        kw = dict(input_names=["x"], output_names=["y"], dynamic_axes={"x": {0: "n"}, "y": {0: "n"}}, opset_version=17)
        try:
            torch.onnx.export(model, x1, str(onx), dynamo=False, **kw)      # classic exporter: no onnxscript needed
        except TypeError:
            torch.onnx.export(model, x1, str(onx), **kw)
        so = ort.SessionOptions()
        so.intra_op_num_threads = so.inter_op_num_threads = 1

        def sess(f):
            s = ort.InferenceSession(str(f), so, providers=["CPUExecutionProvider"])
            return lambda X: s.run(None, {"x": np.ascontiguousarray(X, np.float32)})[0].astype(np.float32)
        r32 = sess(onx)
        add("ONNX Runtime FP32", r32, lambda: r32(X[:1]), os.path.getsize(onx) / 1e6)
        try:
            import onnx
            from onnxconverter_common import float16
            f16 = tmp / "fp16.onnx"
            onnx.save(float16.convert_float_to_float16(onnx.load(str(onx)), keep_io_types=True), str(f16))
            r16 = sess(f16)
            add("ONNX Runtime FP16", r16, lambda: r16(X[:1]), os.path.getsize(f16) / 1e6)
        except Exception as e:
            rows.append({"runtime": "ONNX Runtime FP16", "note": f"not run: {type(e).__name__}: {str(e)[:120]}"})
        from onnxruntime.quantization import QuantType, quantize_dynamic
        i8 = tmp / "int8.onnx"
        quantize_dynamic(str(onx), str(i8), weight_type=QuantType.QInt8)
        r8 = sess(i8)
        add("ONNX Runtime INT8 (post-training dynamic quantization)", r8, lambda: r8(X[:1]), os.path.getsize(i8) / 1e6)
    except ImportError as e:
        rows.append({"runtime": "ONNX Runtime (all rows)", "note": f"not run: {e} -- pip install onnx onnxruntime onnxconverter-common"})
    rows.append({"runtime": "TFLite INT8", "note": "not attempted: no TensorFlow toolchain in this project"})
    write("D22", "Selector runtime and precision", rows,
          f"video_runtime.py; frozen selector (seed 0), {len(te)} dev held-out images of split seed 0; ms = median of 200 "
          f"single-thumbnail calls on one CPU thread after 20 warm-up calls; dE = mean E change of the chosen prototype "
          f"vs FP32 (full metric, 256 px).")


# ---------------------------------------------------------------------------- S7: profile
def s7(size=256, images="data/Color250_rgb"):
    import glob
    import tracemalloc
    import cv2
    man = manifest()
    dec = pipeline.Decolorizer.load(str(paths.FROZEN / "final_np.npz"))
    files = sorted(glob.glob(str(paths.ROOT / images / "*.png")))[:8]
    frames = []
    for f in files:
        im = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB)
        frames.append(cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA))
    k = [0]

    def nxt():
        k[0] = (k[0] + 1) % len(frames)
        return frames[k[0]]
    npx = size * size
    sel = dec.selector
    cu0 = dec.cues(frames[0])
    if dec.energy:
        import lu_rt
        n = len(lu_rt.pairs(size, size, sel.variant)[0])
        nc, K = len(dec.cols), len(dec.protos)
        sel_macs = 2 * n * 17 + n * nc * K + 8 * n * K           # CIELab of the sampled pixels, differences, energy
        sel_stage = ("Selection (Lu's energy over every prototype)", lambda: sel.scores(frames[0], cu0, dec.w), sel_macs,
                     f"{n} pixel pairs x {K} prototypes")
        prep_stage = None
    else:
        th0 = pipeline.thumbnail(frames[0], sel.img)
        D, P, depth, T = sel.dim, sel.patch, sel.depth, (sel.img // sel.patch) ** 2 + 1
        vit_macs = T * 3 * P * P * D + depth * (T * D * 3 * D + 2 * T * T * D + T * D * D + 2 * T * D * 2 * D) + D * len(dec.protos)
        sel_stage = ("Selector forward pass", lambda: sel.logits(th0), vit_macs, "numpy ViT")
        prep_stage = ("Thumbnail preparation", lambda: pipeline.thumbnail(nxt(), sel.img), npx * 3, "cv2 INTER_AREA")
    a_b = lambda f: pipeline._ab(f)

    def chroma_axis(f):
        a, b = pipeline._ab(f)
        da, db = a - a.mean(), b - b.mean()
        n1 = da.size - 1
        cov = np.array([[np.vdot(da, da) / n1, np.vdot(da, db) / n1], [np.vdot(da, db) / n1, np.vdot(db, db) / n1]])
        ax = np.linalg.eigh(cov)[1][:, -1]
        return da * ax[0] + db * ax[1]
    stages = [("Colour conversion (sRGB -> a*b*)", lambda: a_b(nxt()), npx * (9 + 6 + 2), "LUT gamma, 3x3 matrix, cube root, a*/b*"),
              ("Chroma axis (covariance + eigenvector + projection)", lambda: chroma_axis(nxt()), npx * (9 + 6 + 2 + 7), "includes the conversion"),
              ("Normalisation (full chroma cue)", lambda: pipeline.chroma_cue(nxt()), npx * (9 + 6 + 2 + 7 + 3), "full chroma cue incl. min-max"),
              *([prep_stage] if prep_stage else []), sel_stage,
              ("Cue bank (every cue the codebook uses)", lambda: dec.cues(nxt()), None, "+".join(dec.cue_names)),
              ("Fusion", lambda: pipeline.fuse(cu0, dec.w[0]), npx * len(dec.cols), "weighted sum + clip"),
              ("Total (whole frame)", lambda: dec(nxt()), None,
               "cue bank + selection + fusion" if dec.energy else "thumbnail + selector + cue bank + fusion")]
    if "CHROMA" not in dec.cue_names:
        stages = [st for st in stages if not st[0].startswith(("Colour conversion", "Chroma axis", "Normalisation"))]
    rows = []
    for name, fn, macs, note in stages:
        med, p95 = timed(fn, n=100, warm=10)
        tracemalloc.start()
        out = fn()
        peak = tracemalloc.get_traced_memory()[1] / 1e6
        tracemalloc.stop()
        buf = getattr(out, "nbytes", None)
        rows.append({"stage": name, "MACs": macs, "peak_memory_MB": peak, "output_buffer_MB": buf / 1e6 if buf else None,
                     "t_med_ms": med, "t_p95_ms": p95, "note": note})
    tot = rows[-1]["t_med_ms"]
    for r in rows:
        r["share_of_total_pct"] = 100 * r["t_med_ms"] / tot
    write("S7", "Efficiency profiling", rows,
          f"video_runtime.py; frozen model {man['deployed_sha']}; {size}x{size} frames from {images} (8 images cycled), "
          f"one CPU thread, median / p95 of 100 calls after 10 warm-up; peak memory by tracemalloc (numpy buffers); "
          f"MACs counted analytically and approximately (per-pixel arithmetic; ViT exactly: patch embedding, attention, MLP, head; "
          f"Lu's energy: CIELab of the sampled pixels, cue differences times prototypes, the energy per pair and prototype). Stages 1-3 "
          f"are nested (each includes the one before).")


def write(study, title, rows, note):
    out = paths.results_dir(study)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    mc.write_rows(out / "table.csv", rows, fields=keys)
    L = [f"# {study} -- {title}", "", f"_{note} Written {time.strftime('%d %b %Y %H:%M')}._", "",
         "| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    for r in rows:
        L.append("| " + " | ".join("" if r.get(k) is None else (f"{r[k]:.4g}" if isinstance(r.get(k), float) else str(r[k])) for k in keys) + " |")
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", required=True, choices=["D19", "D19S", "D22", "S7"])
    ap.add_argument("--scene-clip", default="data/clips/scene_clip_640.mp4")
    ap.add_argument("--clip", default="data/clips/demo_clip_640.mp4")
    a = ap.parse_args()
    sc = mc.abspath(a.scene_clip)
    both = [("Scene clip", str(sc), str(sc.with_suffix(".json"))), ("Demo clip", str(mc.abspath(a.clip)), None)]
    rec = mc.abspath("data/clips/recorded_clip_640.mp4")
    if rec.exists() and rec.with_suffix(".json").exists():          # make_scene_clip.py --recorded
        both.append(("Recorded clip", str(rec), str(rec.with_suffix(".json"))))
    {"D19": lambda: d19(str(mc.abspath(a.clip))), "D19S": lambda: d19s(both), "D22": d22, "S7": s7}[a.study]()


if __name__ == "__main__":
    main()
