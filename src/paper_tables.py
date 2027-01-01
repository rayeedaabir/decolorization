"""paper_tables.py -- collect every result table into ONE markdown file.

Nothing here computes or types a number: every table is the table.md that the experiment
script wrote from its own CSV, copied in order, with a short protocol text,
the source files, the environment, and a status list of
what is done and what is missing. Re-run it any time; it overwrites only its own output.

    python src/paper_tables.py

Writes results/ALL_TABLES.md.
"""
import hashlib
import json
import platform
import time
from pathlib import Path

import paths

R = paths.RESULTS
CODE = ["m2common.py", "m2setup.py", "targets_v2.py", "codebook_v2.py", "selectors_v2.py", "ablate.py",
        "generalize.py", "freeze.py", "oracle_study.py", "theory_stats.py", "evaluate_test.py", "e4_human.py", "lu_rt.py", "decolorizers.py", "d20_cue_resolution.py", "r6_review.py",
        "downstream.py", "video_runtime.py", "pipeline.py", "fast_metrics.py", "metrics.py", "stats_tools.py", "paths.py",
        "fastpath.py", "equivalence.py", "test_diagnostics.py", "device_check.py", "device_tables.py", "pi_power_bench.py", "live_demo.py", "external_methods.py", "qualitative.py", "make_scene_clip.py", "downstream_posthoc.py", "bench_pipeline.py"]

DEV = ("Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), "
       "none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of "
       "every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted "
       "on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). "
       "Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso "
       "with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best "
       "searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds "
       "in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, "
       "matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.")
SECTIONS = [
    ("REF", "REF", "Reference model", "python src/ablate.py --study REF", DEV),
    ("D1", "D1", "Cue-bank composition", "python src/ablate.py --study D1", DEV + " Each cue bank has its own oracle targets."),
    ("D2", "D2", "Definition of the chroma axis", "python src/ablate.py --study D2", DEV + " Each chroma definition has its own oracle targets."),
    ("D3", "D3", "Colour space for the chroma cue", "python src/ablate.py --study D3", DEV),
    ("D4", "D4", "Cue normalisation", "python src/ablate.py --study D4", DEV + " Fixed range: projection mapped from [-150, 150] to [0, 1]."),
    ("D5", "D5", "Weight constraint", "python src/ablate.py --study D5", DEV + " Out-of-range pixels measured before clipping."),
    ("D6", "D6", "Oracle search", "python src/oracle_study.py", "Every development image; dense simplex grid (step 0.05, 1,771 weightings) as truth."),
    ("D7", "D7", "Screening metric used to score prototypes", "python src/ablate.py --study D7", DEV),
    ("D8", "D8", "Codebook size K (also S3: oracle / ceiling / realized per K)", "python src/ablate.py --study D8", DEV),
    ("D9", "D9", "Codebook construction method", "python src/ablate.py --study D9", DEV),
    ("D10", "D10", "BT.709 prototype and prototype distinctness", "python src/ablate.py --study D10", DEV),
    ("D11", "D11", "Target distribution", "python src/ablate.py --study D11", DEV),
    ("D12", "D12", "Loss", "python src/ablate.py --study D12", DEV),
    ("D13", "D13", "Selection vs regression", "python src/ablate.py --study D13", DEV),
    ("D14", "D14", "Selector family", "python src/ablate.py --study D14", DEV + " Selector ms: one thumbnail, CPU, one thread. "
     "Histogram arms' selector ms include computing the histogram from the thumbnail (measured when the table is "
     "written). Pretrained arms (MobileNetV3-Small, ShuffleNetV2 x0.5, ResNet-18) start from torchvision's ImageNet weights and are "
     "fine-tuned with the reference recipe; histogram arms use 8x8x8 RGB bins + channel means/sds; the last arm uses no "
     "learning (Lu et al.'s energy, as in D23)."),
    ("D15", "D15", "ViT architecture", "python src/ablate.py --study D15", DEV),
    ("D16", "D16", "Thumbnail resolution", "python src/ablate.py --study D16", DEV),
    ("D17", "D17", "Training hyperparameters", "python src/ablate.py --study D17", DEV),
    ("D18", "D18", "Inference rule", "python src/ablate.py --study D18", DEV),
    ("D19", "D19", "Temporal smoothing", "python src/video_runtime.py --study D19", "Fixed demo clip, frozen model."),
    ("D19S", "D19S", "Temporal smoothing on a clip with scene changes (Phase C)", "python src/video_runtime.py --study D19S",
     "Synthetic clip of 16 scenes from development images (make_scene_clip.py) and the demo clip; frozen model; margins fixed before the run."),
    ("D21", "D21q", "Cue arithmetic float32 vs float64 (quality side of D21; timing in bench_pipeline)", "python src/ablate.py --study D21q", DEV),
    ("D22", "D22", "Selector runtime and precision", "python src/video_runtime.py --study D22", "Frozen selector."),
    ("D20", "D20", "Resolution of the chroma cue's statistics", "python src/d20_cue_resolution.py",
     "Native-resolution development images; REF's chosen prototype per image and seed, so only the chroma cue "
     "changes; axis and range estimated at native resolution (deployed), from a 256x256 copy or from the 128x128 "
     "thumbnail, then applied at native resolution; metrics at native resolution."),
    ("A2", "A2", "Interactions found in Phase A: cue bank x weight constraint x selection rule (post-hoc)",
     "python src/ablate.py --study A2",
     DEV + " Post-hoc: designed after Phase A's one-factor tables (D1, D5, D23) and run on the development pool "
     "only, before anything was frozen; the test sets were not touched. Affine = weights sum to 1, negative "
     "allowed, fused grey clipped to [0, 1]; 'rescaled' = min-max stretched instead of clipped."),
    ("A3", "A3", "Checks on A2's best arm before the freeze: codebook size, energy on the shown grey, clipping cap (post-hoc)",
     "python src/ablate.py --study A3",
     DEV + " Post-hoc: designed after A2, development pool only, before the freeze; the test sets were not "
     "touched. Every arm selects with Lu's energy (brief) and needs no training. 'Energy on the clipped grey' "
     "scores each candidate on the grey that is shown (clipped to [0, 1]) instead of on the unclipped weighted "
     "sum; 'cap x %' excludes candidates whose share of sampled pixels outside [0, 1] exceeds x (values fixed "
     "before the run)."),
    ("D20F", "D20F", "Resolution of the chroma cue's statistics, with the selection re-run (A2's best arm)",
     "python src/d20_cue_resolution.py --final",
     "Native-resolution development images; A2's best arm (RGB + C, affine, K = 64, Lu's energy); for each "
     "chroma variant Lu's energy re-selects among the seed's codebook, so the changed cue reaches selection and "
     "fusion; metrics at native resolution."),
    ("D23", "D23", "Candidate set x selection rule (Lu et al.'s real-time method)", "python src/ablate.py --study D23",
     DEV + " Lu's energy (lu_rt.py) picks among the candidates with no training: code form = the circulating "
     "implementation (RGB distance / 1.41, random + neighbour pairs, pairs below 0.05 dropped, sigma 0.05), brief form = "
     "the Technical Brief's text (CIELab distance / 100, 64^2 random pairs, sigma 0.05 from the code). Selector ms for "
     "Lu's energy = pairs + energy over all candidates on one 256-px image (the cue maps are shared with fusion)."),
    ("G1", "G1", "Leave-one-source-out", "python src/generalize.py --test G1",
     "Codebook and selector rebuilt from two sources; scored on every image of the third; 5 seeds."),
    ("G2", "G2", "Per-dataset gap to the oracle", "python src/generalize.py --test G2 [--frozen]",
     "Development rows from the in-source runs; test rows after freezing (test oracle for analysis only)."),
    ("S1", "S1", "Non-concavity of E", "python src/theory_stats.py", "Every development image."),
    ("S2", "S2", "Quantisation bound", "python src/theory_stats.py (after REF)", "Every development image; REF held-out rows."),
    ("R6", "R6", "Rule for the choice of a variant (every arm against its table's best arm)", "python src/r6_review.py",
     "Recomputed from each study's per_image.csv."),
    ("Test sets + E1-E3", "TEST", "Comparison on the test sets; robustness of the evaluation",
     "python src/evaluate_test.py --nr", "Frozen model, native resolution, every test image once. Run by us: BT.709, "
     "BT.709 + stretch, cv2decolor (OpenCV's implementation of Lu et al. 2012), Lu RT in the code form and in the "
     "brief's text form (our reimplementation, lu_rt.py, checked against a line-by-line port of the public C++ code); released outputs as shipped with Color250 and Cadik. GPEP/COPD and DeColorful-Net (three expert styles, no style picked on results): the authors' official "
     "code run by us (external_methods.py; added in Phase C without changing any earlier row). Pixel-identical images within a set "
     "(Color250: 4 pairs) count once in every statistical test; means use every image."),
    ("E4", "E4", "Metric validity against people (Cadik 2008)", "python src/e4_human.py --nr",
     "Cadik's 24 images x 7 released conversions; published paired-comparison scores of 119 subjects (accuracy and "
     "preference); image order established from the raw answers; Kendall tau per image between each metric and "
     "the human scores, mean with 95 % bootstrap CI, Wilcoxon vs 0 with Holm. Our method is not part of this study."),
    ("Recognition", "DOWNSTREAM", "Test accuracy of two classifiers", "python src/downstream.py",
     "Test accuracy at the best-validation epoch; 5 seeds; frozen decolorizer. p over seeds: paired t; p per picture: Wilcoxon on each test picture's share of "
     "seeds classified correctly ."),
    ("Recognition, diagnostics", "DOWNSTREAM_POSTHOC", "Why Flowers-102 loses accuracy (post hoc, Phase C)", "python src/downstream_posthoc.py",
     "Post hoc: designed after Phase B's test accuracies were known. Same pictures, splits, classifiers, seeds and training as the main recognition runs. The fixed-prototype arms test whether it is the change of weights from picture to picture that costs accuracy; names ending in -10 are trained on 10 pictures "
     "per class, as Flowers-102 is. RGB-only variant = the frozen lite file; fixed prototype = the frozen method's most frequent choice on the dataset's training pictures, used for every picture."),
    ("Pictures", "QUAL", "Qualitative figures, gallery, BRISQUE diagnostic (Phase C)", "python src/qualitative.py",
     "Images chosen by a rule written before any picture was made (qualitative.py's header); ablation pictures redrawn from the stored picks and scored again."),
    ("Speed-up check", "EQUIV", "The fast path gives the frozen method's outputs (Phase C)", "python src/equivalence.py",
     "Same prototype and a grey difference of at most 1e-9 required on every development and test image, for all frozen files."),
    ("G1F", "G1F", "Leave-one-source-out, the frozen method (post hoc)", "python src/generalize.py --test G1 --final",
     "G1's folds, images, seeds and pass condition with the frozen configuration; G1 itself ran on the reference model before the freeze."),
    ("Speed-up check, Lu RT", "EQUIV_LU", "Lu RT (brief) through the same fast code gives its own outputs", "python src/equivalence.py --lu",
     "Same rule as EQUIV. Only the timing table uses lu_rt_brief_fast; the test-set tables use lu_rt.py."),
    ("Test-set diagnostics", "TESTDIAG", "Clipped pixels; the method with at most 10 % clipped; photos shared by two test sets (post hoc)", "python src/test_diagnostics.py --nr",
     "The deployed file (seed 0), as in the test-set tables; the other seeds as a range. The capped row is not the method."),
    ("S7", "S7", "Efficiency profiling", "python src/video_runtime.py --study S7", "Frozen model, 256 px, one thread."),
    ("Timing", "timing", "Latency per frame on the PC", "run_all.ps1 -Phase B (steps timing_1t, timing_0t, timing_sizes)",
     "bench_pipeline.py: the first 8 Color250 images (by name) resized to each size, uint8 as a camera delivers them; "
     "200 timed calls after 20 warm-up calls per method and size (size sweep: 50); one thread unless 'Threads' is 0 "
     "(library defaults); median and 95th percentile; plugged in, other programs closed. Lu RT = lu_rt.py (NumPy), "
     "cv2decolor = OpenCV (C++), ours = pipeline.py with the frozen file, original arithmetic; ours_fast / ours_lite_fast = the same outputs "
     "through fastpath.py (EQUIV); lu_rt_brief_fast = Lu RT (brief) through the same fastpath.py code, so that methods and not implementations are compared; gpep_copd, dcn_a = official code of other authors on the CPU; label pc-GPU = DeColorful-Net on the graphics card."),
    ("Devices", "DEVICES", "PC, laptop and Raspberry Pi 5: same outputs, latency, power, live runs", "python src/device_tables.py (after copying the results of the laptop and the Pi)",
     "The same code and frozen files on the three machines. Latency: bench_pipeline.py, one thread. Power: pi_power_bench.py, 60 s per method and size after a "
     "15 s idle baseline, 20 s pause between methods, the Pi 5's own power-management readings summed over its rails (an estimate, not a wall meter). Live runs: live_demo.py; every frame's "
     "times are in the per-frame logs. Same outputs: device_check.py, the PC's choice and grey values against each device's own."),
]


def sha(f):
    try:
        return hashlib.sha256(Path(f).read_bytes()).hexdigest()[:12]
    except OSError:
        return "missing"


def environment():
    lines = [f"- Generated: {time.strftime('%Y-%m-%d %H:%M')}", f"- Python {platform.python_version()} on {platform.platform()}"]
    try:
        import device
        info = device.detect()
        lines.append(f"- Device: {info.label()} -- {info.model}, {info.os}, {info.physical_cores} cores / {info.logical_cores} threads, "
                     f"{info.ram_gb} GB RAM")
    except Exception as e:
        lines.append(f"- Device: not read ({e})")
    for mod in ("numpy", "cv2", "PIL", "scipy", "torch", "torchvision", "onnxruntime", "sklearn", "pyiqa"):
        try:
            m = __import__(mod)
            lines.append(f"- {mod} {getattr(m, '__version__', '?')}")
        except Exception:
            lines.append(f"- {mod}: not installed")
    try:
        import torch
        if torch.cuda.is_available():
            lines.append(f"- GPU (training only): {torch.cuda.get_device_name(0)}")
    except Exception:
        pass
    return lines


def timing_table():
    """timing/table.md from bench_pipeline.py's CSVs: the whole-frame rows, copied as they are."""
    import csv
    d = R / "timing"
    files = sorted(d.glob("bench_*.csv")) if d.exists() else []
    if not files:
        return
    # one session per label and thread count: the newest. Older ones stay in the folder and are named below
    newest = {}
    for f in files:
        newest[f.name.rsplit("_", 1)[0]] = f
    old = [f.name for f in files if f not in newest.values()]
    files = sorted(newest.values())
    L = ["# Timing -- Latency per frame (bench_pipeline.py)", "",
         "_Whole-frame ('total') rows of the newest bench CSV per device label and thread count, copied unchanged (per-stage rows are in the "
         "CSVs). Threads 1 = one thread; 0 = library defaults."
         + (f" Earlier sessions with the same label, kept but not shown: {', '.join(old)}." if old else "") + "_", "",
         "| File | Device label | Threads | Method | Size (px) | Median ms | p95 ms | FPS at median | Drift flag |",
         "|---|---|---|---|---|---|---|---|---|"]
    for f in files:
        with open(f, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r.get("stage") != "total":
                    continue
                L.append(f"| {f.name} | {r['label']} | {r['threads']} | {r['method']} | {r['size']} | "
                         f"{float(r['median_ms']):.2f} | {float(r['p95_ms']):.2f} | {float(r['fps_at_median']):.1f} | "
                         f"{'THROTTLE?' if str(r.get('throttle_flag')) in ('True', '1') else ''} |")
    (d / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    timing_table()
    import device_tables
    device_tables.main()
    out = R / "ALL_TABLES.md"
    L = ["# All result tables, compiled from the CSV files of the experiments", "",
         "_Written by paper_tables.py. Each table below is the table.md its experiment script wrote from its "
         "own CSV (path given); nothing was typed by hand. Re-run `python src/paper_tables.py` after more runs._", "",
         "## Status", "", "| Table | Status | Folder | Command |", "|---|---|---|---|"]
    body = []
    for pid, folder, title, cmd, bp in SECTIONS:
        d = R / folder
        md = d / ("TEST.md" if folder == "TEST" else "table.md")
        ok = md.exists()
        L.append(f"| {pid} -- {title} | {'done ' + time.strftime('%d %b %H:%M', time.localtime(md.stat().st_mtime)) if ok else 'MISSING'} "
                 f"| `results/{folder}/` | `{cmd}` |")
        body += [f"## {pid} -- {title}", "", f"**Protocol.** {bp}", ""]
        if ok:
            text = md.read_text(encoding="utf-8")
            body += ["\n".join(line for line in text.splitlines() if not line.startswith("# ")), ""]
            files = sorted(p.name for p in d.iterdir() if p.is_file() and p.suffix in (".csv", ".png", ".json"))
            body += ["Source files: " + ", ".join(f"`{folder}/{f}`" for f in files), ""]
            meta = d / "meta.json"
            if meta.exists():
                m = json.loads(meta.read_text(encoding="utf-8"))
                parts = [f"{lab}: {m[k]}" for k, lab in (("seeds", "Seeds"), ("reference", "reference arm"),
                                                         ("written", "written"), ("skipped", "skipped arms")) if m.get(k)]
                if parts:
                    body += ["; ".join(parts), ""]
        else:
            body += [f"_Not run yet: `{cmd}`._", ""]
    figs = sorted(str(p.relative_to(R)).replace("\\", "/") for p in R.rglob("*.png"))
    frozen = paths.FROZEN / "FROZEN.md"
    L += ["", "## Environment", ""] + environment() + ["", "## Code version (sha256, first 12)", "",
          "| File | sha256 |", "|---|---|"] + [f"| {c} | {sha(paths.SRC / c)} |" for c in CODE]
    if frozen.exists():
        L += ["", "## Frozen configuration", "", frozen.read_text(encoding="utf-8").replace("# Frozen configuration", "").strip()]
    L += ["", "## Figures produced (results/...)", ""] + [f"- {f}" for f in figs] + [""] + body
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    done = sum(1 for s in SECTIONS if (R / s[1] / ("TEST.md" if s[1] == "TEST" else "table.md")).exists())
    print(f"wrote {paths.rel(out)}: {done}/{len(SECTIONS)} tables present")


if __name__ == "__main__":
    main()
