"""ablate.py -- the generic ablation runner.

One command per ablation table. For every arm and every seed it
builds (or reuses) the codebook, trains the selector, scores the held-out 25 % of the
development pool, and writes the table with these statistics:

    per image : paired Wilcoxon vs the reference arm on each image's mean over seeds,
                matched-pairs rank-biserial r, 95 % bootstrap CI, Holm within the table
    per seed  : mean +- sd over seeds, paired t-test on seed means, Holm within the table

    python src/ablate.py --study REF               # the reference model, 5 seeds (run first)
    python src/ablate.py --study D8                # codebook size K
    python src/ablate.py --list                    # every study and its arms
    python src/ablate.py --study D14 --arms vit,cnn --seeds 0 1 2 3 4

Everything goes to results/<study>/ (per_image.csv, seed_means.csv, table.csv,
table.md, meta.json). Codebooks and their score tables are cached in
artifacts/codebooks/ and reused by every study with the same codebook settings, so
D11-D18 cost only selector training. Every finished (configuration, seed) run is kept in
results/_runs/ and reused by any study that contains the same configuration -- the
reference arm is trained once and is identical in every table. A run that stops can simply
be started again: finished runs are read back, not recomputed (--force recomputes).

No test-benchmark image is touched: the pool is splits/dev_pool.txt, checked image by
image against splits/exclude_test_benchmarks.txt (pixel hash) when the cache is built.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv)
else:
    PLAN = None

import argparse                                   # noqa: E402
import json                                       # noqa: E402
import time                                       # noqa: E402
from pathlib import Path                          # noqa: E402

import numpy as np                                # noqa: E402

import codebook_v2 as cbk                         # noqa: E402
import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import stats_tools as stt                         # noqa: E402

# ---------------------------------------------------------------------------- reference
REF = dict(cues="R,G,B,CHROMA", targets=None, constraint="simplex", screen="q5_2500",
           cb_method="kmeans", K=16, bt709=True, drop_nearest=False,
           selector="vit", thumb=128, patch=16, dim=64, depth=3, heads=4,
           formulation="select", target="soft", temp=0.02, loss="kl",
           lr=3e-4, epochs=60, bs=16, aug="none", infer="argmax", precision="float64")
CB_FIELDS = ("cues", "targets", "constraint", "screen", "cb_method", "K", "bt709", "drop_nearest")
R = "(reference)"

STUDIES = {
    "REF": ("Reference model",
            [(f"Reference {R}", {})]),
    "D1": ("Cue-bank composition",
           [("RGB", {"cues": "R,G,B"}), (f"RGB + C {R}", {}), ("RGB + MSR", {"cues": "R,G,B,MSR"}),
            ("RGB + C + (1-C)", {"cues": "R,G,B,CHROMA,INVCHROMA"}),
            ("RGB + MSR + C", {"cues": "R,G,B,MSR,CHROMA"}),
            ("RGB + MSR + C + (1-C)", {"cues": "R,G,B,MSR,CHROMA,INVCHROMA"})]),
    "D2": ("Definition of the chroma axis",
           [(f"Leading eigenvector of (a*, b*) {R}", {}), ("Fixed a*", {"cues": "R,G,B,CH_A"}),
            ("Fixed b*", {"cues": "R,G,B,CH_B"}), ("Chroma magnitude sqrt(a*^2 + b*^2)", {"cues": "R,G,B,CH_MAG"}),
            ("RGB-PCA 2nd component", {"cues": "R,G,B,PCA2"}),
            ("YCbCr Cb / Cr (two cues)", {"cues": "R,G,B,CB,CR"})]),
    "D3": ("Colour space for the chroma cue",
           [(f"CIELAB {R}", {}), ("Oklab", {"cues": "R,G,B,CH_OKLAB"}), ("CIELUV", {"cues": "R,G,B,CH_LUV"}),
            ("YCbCr (linear, cheap)", {"cues": "R,G,B,CH_YCC"})]),
    "D4": ("Cue normalisation",
           [(f"Per-image min-max {R}", {}), ("Percentile clip (1-99 %) + rescale", {"cues": "R,G,B,CH_P99"}),
            ("Fixed global range (no per-image stretch)", {"cues": "R,G,B,CH_FIX"})]),
    "D5": ("Weight constraint",
           [(f"Simplex (convex) {R}", {}), ("Non-negative, no sum-to-one (+ rescale)", {"constraint": "stretch"}),
            ("Affine (negative weights allowed, sum-to-one, clipped)", {"constraint": "affine"})]),
    "D7": ("Screening metric used to score prototypes",
           [(f"tau 5..40, 2500 pairs {R}", {}), ("tau 5..40, 10 000 pairs", {"screen": "q5_10000"}),
            ("tau 1..40, 2500 pairs", {"screen": "q1_2500"}), ("Full metric", {"screen": "full"})]),
    "D8": ("Codebook size K",
           [(f"K = {k}" + (f" {R}" if k == 16 else ""), {"K": k}) for k in (4, 8, 12, 16, 24, 32, 64)]),
    "D9": ("Codebook construction method",
           [(f"k-means + BT.709 {R}", {}), ("k-medoids + BT.709", {"cb_method": "kmedoids"}),
            ("GMM means + BT.709", {"cb_method": "gmm"}),
            ("E-weighted greedy coverage", {"cb_method": "facility"}),
            ("Uniform simplex grid, 16 points", {"cb_method": "grid"}),
            ("Lu et al. 66-point RGB grid", {"cb_method": "lu66", "K": 66})]),
    "D10": ("BT.709 prototype and prototype distinctness",
            [(f"K = 16 with BT.709 as P0 {R}", {}),
             ("K = 16 without forced BT.709", {"bt709": False}),
             ("K = 15: prototype nearest BT.709 removed", {"drop_nearest": True})]),
    "D11": ("Target distribution",
            [(f"Soft, T = {t}" + (f" {R}" if t == 0.02 else ""), {"temp": t})
             for t in (0.005, 0.01, 0.02, 0.05, 0.1)] + [("Hard (one-hot arg-max)", {"target": "hard"})]),
    "D12": ("Loss",
            [(f"KL to soft targets {R}", {}), ("Cross-entropy to hard targets", {"loss": "ce"}),
             ("Expected-E (maximise sum softmax * E)", {"loss": "expE"})]),
    "D13": ("Selection vs regression",
            [("BT.709 (fixed)", {"virtual": "bt709"}),
             ("Best single global weighting", {"virtual": "single"}),
             ("Regression, unconstrained", {"formulation": "reg_free"}),
             ("Regression, simplex-projected", {"formulation": "reg_proj"}),
             ("Regression, softmax-parameterised", {"formulation": "reg_softmax"}),
             ("Exhaustive scoring of all K (quick metric)", {"virtual": "exhaustive"}),
             (f"Selection {R}", {})]),
    "D14": ("Selector family",
            [(f"ViT {R}", {}), ("Small CNN", {"selector": "cnn"}),
             ("MobileNetV3-Small (pretrained)", {"selector": "mnv3s"}),
             ("ShuffleNetV2 x0.5 (pretrained)", {"selector": "shufflenet"}),
             ("ResNet-18 (pretrained; large reference)", {"selector": "resnet18"}),
             ("MLP on colour histograms", {"selector": "hist_mlp", "lr": 1e-3}),
             ("Linear (softmax regression) on colour histograms", {"selector": "linear", "lr": 1e-3}),
             ("kNN on colour histograms", {"selector": "knn"}),
             ("Gradient-boosted trees", {"selector": "gbt"}),
             ("No learning: Lu et al.'s energy picks the prototype (code form)", {"virtual": "lu_code"})]),
    "D15": ("ViT architecture",
            [(f"depth 3, width 64, heads 4, patch 16 {R}", {}),
             ("depth 2", {"depth": 2}), ("depth 4", {"depth": 4}), ("width 32", {"dim": 32}),
             ("width 96", {"dim": 96}), ("heads 2", {"heads": 2}), ("heads 8", {"heads": 8}),
             ("patch 8", {"patch": 8}), ("patch 32", {"patch": 32})]),
    "D16": ("Thumbnail resolution",
            [(f"{s} px" + (f" {R}" if s == 128 else ""), {"thumb": s}) for s in (64, 96, 128, 160, 224)]),
    "D17": ("Training hyperparameters",
            [(f"lr 3e-4, 60 epochs, batch 16, no aug {R}", {}), ("lr 1e-4", {"lr": 1e-4}),
             ("lr 1e-3", {"lr": 1e-3}), ("30 epochs", {"epochs": 30}), ("120 epochs", {"epochs": 120}),
             ("batch 8", {"bs": 8}), ("batch 32", {"bs": 32}), ("flip augmentation", {"aug": "flips"})]),
    "D18": ("Inference rule",
            [(f"Hard arg-max {R}", {}), ("Top-2 softmax-weighted blend", {"infer": "top2"}),
             ("Full softmax-weighted blend", {"infer": "softmax"})]),
    "D21q": ("Cue arithmetic: float32 vs float64 (quality side of D21)",
             [(f"float64 {R}", {}), ("float32", {"precision": "float32"})]),
    # D23: where does the gain over Lu et al.'s real-time method come from --
    # the candidate set or the selection rule? Lu's energy needs no training (lu_rt.py).
    "D23": ("Candidate set x selection rule (vs Lu et al.'s real-time method)",
            [(f"Our codebook (K = 16, RGB + C) + learned ViT {R}", {}),
             ("Our codebook + Lu's energy (code form)", {"virtual": "lu_code"}),
             ("Our codebook + Lu's energy (brief's text)", {"virtual": "lu_brief"}),
             ("Lu's 66-point RGB grid + learned ViT", {"cb_method": "lu66", "K": 66}),
             ("Lu's 66-point RGB grid + Lu's energy (code form) = Lu RT", {"cb_method": "lu66", "K": 66, "virtual": "lu_code"}),
             ("Lu's 66-point RGB grid + Lu's energy (brief's text)", {"cb_method": "lu66", "K": 66, "virtual": "lu_brief"})]),
    # A2 (post hoc, after Phase A): Phase A found three effects one factor at a time --
    # the chroma cue lowers E (D1), affine weights raise it (D5), Lu's brief-form energy selects
    # better than the ViT (D23). A2 crosses them (2 x 2 x 2) so the final configuration is chosen
    # from measured combinations, not from adding up single-factor effects. Development pool only.
    "A2": ("Interactions found in Phase A: cue bank x weight constraint x selection rule (post-hoc)",
           [(f"RGB + C, convex, learned ViT {R}", {}),
            ("RGB, convex, learned ViT", {"cues": "R,G,B"}),
            ("RGB + C, affine, learned ViT", {"constraint": "affine"}),
            ("RGB, affine, learned ViT", {"cues": "R,G,B", "constraint": "affine"}),
            ("RGB + C, convex, Lu's energy (brief)", {"virtual": "lu_brief"}),
            ("RGB, convex, Lu's energy (brief)", {"cues": "R,G,B", "virtual": "lu_brief"}),
            ("RGB + C, affine, Lu's energy (brief)", {"constraint": "affine", "virtual": "lu_brief"}),
            ("RGB, affine, Lu's energy (brief)", {"cues": "R,G,B", "constraint": "affine", "virtual": "lu_brief"}),
            ("RGB + C, affine rescaled instead of clipped, learned ViT", {"constraint": "affine_stretch"}),
            ("RGB + C, affine, MLP on colour histograms", {"constraint": "affine", "selector": "hist_mlp", "lr": 1e-3}),
            ("RGB, affine, MLP on colour histograms", {"cues": "R,G,B", "constraint": "affine", "selector": "hist_mlp", "lr": 1e-3}),
            # single-factor winners stacked on the affine arms (D8: K = 64, D16: 224-px thumbnail)
            ("RGB, affine, K = 64, 224-px thumbnail, learned ViT", {"cues": "R,G,B", "constraint": "affine", "K": 64, "thumb": 224}),
            ("RGB + C, affine, K = 64, 224-px thumbnail, learned ViT", {"constraint": "affine", "K": 64, "thumb": 224}),
            ("RGB, affine, K = 64, Lu's energy (brief)", {"cues": "R,G,B", "constraint": "affine", "K": 64, "virtual": "lu_brief"}),
            ("RGB + C, affine, K = 64, Lu's energy (brief)", {"constraint": "affine", "K": 64, "virtual": "lu_brief"}),
            # learned shortlist + training-free check: does learning add anything over Lu's energy?
            ("RGB + C, convex, ViT top 3 + Lu's energy (brief) picks", {"infer": "top3_lu"}),
            ("RGB, affine, ViT top 3 + Lu's energy (brief) picks", {"cues": "R,G,B", "constraint": "affine", "infer": "top3_lu"}),
            ("RGB + C, affine, ViT top 3 + Lu's energy (brief) picks", {"constraint": "affine", "infer": "top3_lu"}),
            ("Reference point: Lu's 66 RGB grid + Lu's energy (brief) (D23's best)",
             {"cb_method": "lu66", "K": 66, "virtual": "lu_brief"}),
            ("Cost reference: RGB + C, affine, exhaustive quick-metric scoring", {"constraint": "affine", "virtual": "exhaustive"})]),
    # A3 (post hoc, after A2): A2's best arm (RGB + C, affine, K = 64, Lu's energy)
    # checked before the freeze. (1) K: D8 varied K with the ViT only; with energy selection the
    # cost grows with K, so R6 needs the cheaper sizes. (2) Lu's energy scored the unclipped sum;
    # with affine weights the grey that is shown is clipped, so score that instead (no parameter).
    # (3) A cap on clipping, three values fixed before the run, as a trade-off curve. Dev pool only.
    "A3": ("Checks on A2's best arm before the freeze: codebook size, energy on the shown (clipped) grey, clipping cap (post-hoc)",
           [(f"RGB + C, affine, K = 64, Lu's energy (A2's best) {R}", {"constraint": "affine", "K": 64, "virtual": "lu_brief"}),
            ("K = 16", {"constraint": "affine", "virtual": "lu_brief"}),
            ("K = 32", {"constraint": "affine", "K": 32, "virtual": "lu_brief"}),
            ("K = 48", {"constraint": "affine", "K": 48, "virtual": "lu_brief"}),
            ("K = 96", {"constraint": "affine", "K": 96, "virtual": "lu_brief"}),
            ("Energy on the clipped grey (what is shown)", {"constraint": "affine", "K": 64, "virtual": "lu_brief_clip"}),
            ("Energy on the clipped grey, clipping cap 10 %", {"constraint": "affine", "K": 64, "virtual": "lu_brief_clip", "cap": 0.10}),
            ("Energy on the clipped grey, clipping cap 5 %", {"constraint": "affine", "K": 64, "virtual": "lu_brief_clip", "cap": 0.05}),
            ("Energy on the clipped grey, clipping cap 2 %", {"constraint": "affine", "K": 64, "virtual": "lu_brief_clip", "cap": 0.02}),
            ("RGB only (A2's twin)", {"cues": "R,G,B", "constraint": "affine", "K": 64, "virtual": "lu_brief"}),
            ("RGB only, energy on the clipped grey", {"cues": "R,G,B", "constraint": "affine", "K": 64, "virtual": "lu_brief_clip"}),
            ("Reference point: Lu's 66 RGB grid + Lu's energy (brief)", {"cb_method": "lu66", "K": 66, "virtual": "lu_brief"})]),
}
HIST_SELECTORS = ("hist_mlp", "linear", "knn", "gbt")
LU_VIRTUAL = ("lu_code", "lu_brief", "lu_code_clip", "lu_brief_clip")   # training-free: Lu's energy picks
LU_SHORTLIST = "top3_lu"                      # A2: selector's top 3, then Lu's energy (brief) picks
PICK_ONE = ("argmax", LU_SHORTLIST)           # inference rules that output one prototype
METRICS = ("E", "CCPR", "CCFR", "CCPR_iso", "OOR")


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------------------- pieces
class Context:
    """Pool, targets and thumbnails, loaded once per run."""

    def __init__(self, workers):
        self.workers = workers
        self.pool = mc.dev_pool(workers)
        self._targets, self._thumbs, self._hist = {}, {}, {}

    def targets(self, cfg):
        cues = mc.parse_cues(cfg["cues"])
        con = cfg.get("constraint", "simplex")
        f = Path(cfg["targets"]) if cfg["targets"] else mc.default_targets(cues, con)
        if f not in self._targets:
            if not f.exists():
                if cues == mc.REF_CUES and con == "simplex":
                    raise SystemExit(f"missing {paths.rel(f)} -- it is in the repository; cue_search.py makes it again")
                log(f"[targets] {paths.rel(f)} not found: running the oracle for {'+'.join(cues)}, "
                    f"{con} ({len(self.pool)} images)")
                import targets_v2
                targets_v2.compute_targets(self.pool, cues, f, self.workers, constraint=con)
            self._targets[f] = mc.load_targets(f, self.pool, cues, con)
        return cues, self._targets[f]

    def inputs(self, cfg):
        s = int(cfg["thumb"])
        if s not in self._thumbs:
            self._thumbs[s] = self.pool.thumbs(s)
        if cfg["selector"] in HIST_SELECTORS:
            if s not in self._hist:
                import selectors_v2 as sv
                self._hist[s] = sv.hist_features(self._thumbs[s])
            return self._hist[s]
        return self._thumbs[s]


def get_codebook(ctx, cfg, seed, split):
    """Codebook fitted on the split's training images + its score tables (cached on disk)."""
    cues, T = ctx.targets(cfg)
    tr, te = mc.make_split(split, ctx.pool.src, seed)
    spec = {k: cfg[k] for k in CB_FIELDS}
    spec.update(seed=seed, split=split, targets_sha=T["sha"], pool=ctx.pool.key, v=1)
    key = mc.config_key(spec)
    f = paths.ensure(paths.CODEBOOKS) / f"cb_{mc.cue_tag(cues)}_{cfg['cb_method']}_k{cfg['K']}_s{seed}_{key}.npz"
    if f.exists():
        z = np.load(f, allow_pickle=True)
        return cues, T, tr, te, {k: z[k] for k in z.files}, f
    t0 = time.perf_counter()
    P = cbk.fit(T["W"][tr], cues, cfg["cb_method"], cfg["K"], seed, cfg["bt709"],
                cfg["drop_nearest"], ctx.pool, tr, ctx.workers, cfg["constraint"])
    S = mc.score_protos(ctx.pool, cues, P, np.arange(len(ctx.pool)), te, ctx.workers,
                        f"codebook K={len(P)} s{seed}", mode=fuse_mode(cfg), screen=cfg["screen"])
    p5 = mc.to5(P, cues)
    np.savez_compressed(f, protos=P, protos5=p5 if p5 is not None else np.zeros((0, 5)),
                        cues=np.array(cues), spec=np.array(json.dumps(spec)), **S)
    log(f"  [codebook] {len(P)} prototypes, {time.perf_counter() - t0:.0f} s -> {paths.rel(f)}")
    z = np.load(f, allow_pickle=True)
    return cues, T, tr, te, {k: z[k] for k in z.files}, f


def feature_ms(ctx, cfg, reps=50):
    """Median ms of the colour-histogram features of one thumbnail (one thread)."""
    import selectors_v2 as sv
    th = np.ascontiguousarray(ctx.pool.thumbs(int(cfg["thumb"]))[:1])
    sv.hist_features(th)
    t = []
    for _ in range(reps):
        t0 = time.perf_counter_ns()
        sv.hist_features(th)
        t.append((time.perf_counter_ns() - t0) / 1e6)
    return float(np.median(t))


def fuse_mode(cfg):
    return "stretch" if cfg.get("constraint") in mc.STRETCHED else "clip"


def run_seed(ctx, study, arm, cfg, seed, split="dev", save_model=None):
    """One arm, one seed -> (rows, meta). rows: one dict per held-out image."""
    import selectors_v2 as sv
    cues, T, tr, te, CB, cb_file = get_codebook(ctx, cfg, seed, split)
    protos = CB["protos"]
    Eq = CB["E_quick"]
    j_single = int(np.nanargmax(np.nanmean(Eq[tr], 0)))
    meta = {"K": len(protos), "codebook": paths.rel(cb_file), **cbk.stats(protos),
            "n_train": len(tr), "n_test": len(te)}
    virtual = cfg.get("virtual")
    fitted = None
    if virtual == "bt709":
        bt = mc.bt709_weights(cues)
        j0 = int(np.argmin(np.abs(protos - bt).sum(1)))
        if np.abs(protos[j0] - bt).sum() > 1e-9:
            raise SystemExit("this codebook has no BT.709 prototype")
        pred = np.full(len(te), j0)
    elif virtual == "single":
        pred = np.full(len(te), j_single)
    elif virtual == "exhaustive":
        pred = np.nanargmax(Eq[te], 1)
    elif virtual in LU_VIRTUAL:                          # D23: Lu et al.'s criterion, no training
        import lu_rt
        variant = virtual.split("_")[1]
        clip = virtual.endswith("_clip")                   # A3: energy on the clipped grey
        cap = cfg.get("cap")                               # A3: clipping cap (share of sampled pixels)
        pred, t = np.zeros(len(te), np.int64), []
        for n, i in enumerate(te):
            img = np.asarray(ctx.pool.imgs[i])
            st = mc.cue_maps(img, cues)
            t0 = time.perf_counter_ns()
            pred[n] = lu_rt.select_from_cues(img, st, protos, variant, clip=clip, cap=cap)
            t.append((time.perf_counter_ns() - t0) / 1e6)
        meta["selector_cpu_ms"] = float(np.median(t))            # pairs + energy over all K, one 256-px image
    else:
        X = ctx.inputs(cfg)
        fitted = sv.train(cfg, X[tr], Eq[tr], T["W"][tr], seed, log=log)
        meta.update(fitted.meta)
        meta["selector_cpu_ms"] = fitted.cpu_ms(X[tr[0]])
        if save_model:
            fitted.save(save_model)
        if len(te) == 0:
            return [], meta, fitted, CB
        out = fitted.outputs(X[te])
        pred = out.argmax(1) if cfg["formulation"] == "select" else np.full(len(te), -1)
        if cfg["formulation"] == "select" and cfg["infer"] == LU_SHORTLIST:
            # A2 (post hoc): the selector shortlists its top 3 prototypes, Lu's energy (brief's
            # text) picks one of them. k = 3 fixed in advance, not tuned.
            import lu_rt
            top = np.argsort(-out, 1)[:, :3]
            t = []
            for n, i in enumerate(te):
                img = np.asarray(ctx.pool.imgs[i])
                st = mc.cue_maps(img, cues)
                t0 = time.perf_counter_ns()
                pred[n] = top[n, lu_rt.select_from_cues(img, st, protos[top[n]], "brief")]
                t.append((time.perf_counter_ns() - t0) / 1e6)
            meta["rerank_cpu_ms"] = float(np.median(t))
            meta["selector_cpu_ms"] = float(meta["selector_cpu_ms"]) + meta["rerank_cpu_ms"]
    if len(te) == 0:
        return [], meta, fitted, CB
    lookup = (virtual is not None or (cfg["formulation"] == "select" and cfg["infer"] in PICK_ONE
                                      and cfg["precision"] == "float64"))
    if lookup:
        M = {m: CB[m][te, pred] for m in METRICS}
    else:
        if cfg["formulation"] == "select" and cfg["infer"] in PICK_ONE:
            Wp = protos[pred]                                   # float32 check (D21q)
        else:
            Wp = sv.weights_from_outputs(cfg, out, protos)
        M = mc.score_weights(ctx.pool, cues, te, Wp, ctx.workers, cfg["precision"], "score", fuse_mode(cfg))
    best = np.nanargmax(CB["E"][te], 1)
    rows = []
    for n, i in enumerate(te):
        rows.append(dict(study=study, arm=arm, seed=seed, image=ctx.pool.paths[i], source=ctx.pool.src[i],
                         pred=int(pred[n]), E=M["E"][n], CCPR=M["CCPR"][n], CCFR=M["CCFR"][n],
                         CCPR_iso=M["CCPR_iso"][n], OOR=M["OOR"][n], E_bt709=T["E_fixed"][i],
                         E_single=CB["E"][i, j_single], E_ceiling=CB["E"][i, best[n]],
                         E_oracle=T["E_oracle"][i], top1=int(pred[n] == best[n]) if pred[n] >= 0 else -1))
    meta["prototypes_used"] = int(len(set(int(p) for p in pred if p >= 0)))
    if cfg["screen"] != "q5_2500" or study == "D7":      # D7: how well the screen ranks prototypes
        from scipy.stats import spearmanr
        q, f = CB["E_quick"][te], CB["E"][te]
        rc = [spearmanr(q[n], f[n])[0] for n in range(len(te))]
        meta["screen_rank_corr"] = float(np.nanmean(rc))
        meta["screen_top1_agree_pct"] = float(np.mean(q.argmax(1) == f.argmax(1)) * 100)
    return rows, meta, fitted, CB


def cue_ms(ctx, cues, n=20, reps=5):
    """Median cue-bank time per 256x256 image, this process (1 thread)."""
    t = []
    for i in range(min(n, len(ctx.pool))):
        img = np.array(ctx.pool.imgs[i])
        mc.cue_maps(img, cues)
        for _ in range(reps):
            t0 = time.perf_counter_ns()
            mc.cue_maps(img, cues)
            t.append((time.perf_counter_ns() - t0) / 1e6)
    return float(np.median(t))


def screen_ms(ctx, cfg, n=10):
    """Median time to score 16 prototypes with this screening metric on one image."""
    from fast_metrics import ContrastScorer
    cues = mc.parse_cues(cfg["cues"])
    P = np.random.default_rng(0).dirichlet(np.ones(len(cues)), 16)
    t = []
    for i in range(min(n, len(ctx.pool))):
        img = np.array(ctx.pool.imgs[i])
        st = mc.cue_maps(img, cues)
        t0 = time.perf_counter_ns()
        sc = ContrastScorer(img / 255.0, **mc.SCREENS[cfg["screen"]])
        for w in P:
            sc.E(np.clip((st * w[:, None, None]).sum(0), 0, 1))
        t.append((time.perf_counter_ns() - t0) / 1e6)
    return float(np.median(t))


# ---------------------------------------------------------------------------- table
def summarise(rows, arms, ref):
    """Seed-level and image-level statistics -> table rows."""
    seeds = sorted({r["seed"] for r in rows})
    by = {}
    for r in rows:
        by.setdefault(r["arm"], []).append(r)
    seed_means, table = [], []
    img_E = {}
    for arm in arms:
        rs = by.get(arm, [])
        if not rs:
            continue
        sm = {}
        for s in seeds:
            x = [r for r in rs if r["seed"] == s]
            if x:
                d = {"arm": arm, "seed": s, "n": len(x)}
                for m in METRICS + ("E_bt709", "E_single", "E_ceiling", "E_oracle"):
                    v = np.array([r[m] for r in x], float)
                    d[m] = float(v[np.isfinite(v)].mean()) if np.isfinite(v).any() else float("nan")
                t1 = [r["top1"] for r in x if r["top1"] >= 0]
                d["top1_pct"] = 100 * float(np.mean(t1)) if t1 else float("nan")
                sm[s] = d
                seed_means.append(d)
        per_img = {}
        for r in rs:
            per_img.setdefault(r["image"], []).append(r["E"])
        img_E[arm] = per_img
        row = {"arm": arm, "n_seeds": len(sm), "n_images_per_seed": int(np.mean([d["n"] for d in sm.values()]))}
        for m in METRICS + ("E_bt709", "E_single", "E_ceiling", "E_oracle", "top1_pct"):
            v = np.array([d[m] for d in sm.values()], float)
            v = v[np.isfinite(v)]                 # a metric an arm does not have (e.g. top-1 for regression) stays blank
            row[m] = float(v.mean()) if len(v) else float("nan")
            row[m + "_sd"] = float(v.std(ddof=1)) if len(v) > 1 else float("nan")
        row["gap_ceiling_minus_E"] = row["E_ceiling"] - row["E"]
        row["gain_vs_bt709_pct"] = 100 * (row["E"] - row["E_bt709"]) / row["E_bt709"]
        row["share_of_oracle_gain_pct"] = 100 * (row["E"] - row["E_bt709"]) / max(1e-12, row["E_oracle"] - row["E_bt709"])
        row["_seed_E"] = {s: d["E"] for s, d in sm.items()}
        table.append(row)
    # image-level paired tests vs the reference (each image: mean over its held-out seeds)
    if ref in img_E:
        imgs = sorted(set.intersection(*[set(v) for v in img_E.values()]))
        arms_vec = {a: np.array([np.mean(img_E[a][i]) for i in imgs]) for a in img_E}
        fam = {f["arm"]: f for f in stt.compare_family(arms_vec, ref)}
        sref = next(t for t in table if t["arm"] == ref)["_seed_E"]
        sp = {}
        for t in table:
            if t["arm"] != ref:
                common = sorted(set(sref) & set(t["_seed_E"]))
                sp[t["arm"]] = stt.seed_compare([t["_seed_E"][s] for s in common],
                                                [sref[s] for s in common])["p"]
        adj = dict(zip(sp, stt.holm(list(sp.values())))) if sp else {}
        for t in table:
            f = fam.get(t["arm"], {})
            t["n_paired_images"] = len(imgs)
            t["dE_vs_ref"] = f.get("mean_diff", 0.0) if t["arm"] != ref else 0.0
            t["ci_lo"], t["ci_hi"] = f.get("ci_lo", float("nan")), f.get("ci_hi", float("nan"))
            t["p_image_holm"] = f.get("p_holm", float("nan"))
            t["r"] = f.get("r", float("nan"))
            t["p_seed_holm"] = float(adj.get(t["arm"], float("nan")))
    for t in table:
        t.pop("_seed_E", None)
    return table, seed_means


def fmt(v, d=4):
    return "" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{d}f}"


def write_markdown(path, study, title, table, metas, ref):
    L = [f"# {study} -- {title}", "",
         f"_Written by ablate.py on {time.strftime('%d %b %Y %H:%M')}. Held-out 25 % of the development "
         f"pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. "
         f"Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the "
         f"reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._", "",
         "| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | "
         "Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |",
         "|" + "---|" * 17]
    for t in table:
        m = metas.get(t["arm"], {})
        is_ref = t["arm"] == ref
        ci = "—" if is_ref else f"{t.get('dE_vs_ref', 0):+.4f} [{fmt(t.get('ci_lo'))}, {fmt(t.get('ci_hi'))}]"
        L.append("| " + " | ".join([
            f"**{t['arm']}**" if is_ref else t["arm"],
            f"{t['E']:.4f} ± {fmt(t['E_sd'])}", ci, fmt(t["CCPR"]), fmt(t["CCFR"]),
            fmt(t["CCPR_iso"]), fmt(t["E_ceiling"]), fmt(t["gap_ceiling_minus_E"]), fmt(t["E_oracle"]),
            f"{t['gain_vs_bt709_pct']:+.2f} %", fmt(t["top1_pct"], 1),
            f"{m.get('prototypes_used', '')}/{m.get('K', '')}", str(m.get("params", "")),
            fmt(m.get("selector_cpu_ms"), 3),
            "—" if is_ref else fmt(t.get("p_image_holm"), 4), "—" if is_ref else fmt(t.get("r"), 3),
            "—" if is_ref else fmt(t.get("p_seed_holm"), 4)]) + " |")
    L += ["", "Same images and seeds in every row (paired). BT.709 E and the oracle E come from the "
          "oracle targets; ceiling = best prototype of the arm's own codebook per image."]
    extra = {a: m for a, m in metas.items() if m}
    if extra:
        oor = {t["arm"]: t.get("OOR") for t in table}
        L += ["", "| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | "
              "Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | "
              "Screen ms (16 prototypes) | Training s (GPU) |", "|" + "---|" * 9]
        for a, m in extra.items():
            L.append(f"| {a} | {m.get('K', '')} | {fmt(m.get('min_L1'), 3)} / {fmt(m.get('median_L1'), 3)} / "
                     f"{fmt(m.get('max_L1'), 3)} | {fmt(m.get('cue_ms'), 2)} | {fmt(oor.get(a), 3)} | "
                     f"{fmt(m.get('screen_rank_corr'), 3)} | {fmt(m.get('screen_top1_agree_pct'), 1)} | "
                     f"{fmt(m.get('screen_ms'), 1)} | {m.get('train_s', '')} |")
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------- study
def part_file(cfg, seed, split):
    """One finished (configuration, seed, split) run, shared by every study: the reference
    arm is computed once and is identical in every table that contains it."""
    return paths.RESULTS / "_runs" / f"{mc.config_key({'cfg': cfg, 'seed': seed, 'split': split, 'v': 1})}.json"


def run_study(study, seeds, workers, arms_filter=None, force=False, overrides=None, ctx=None):
    title, arms = STUDIES[study]
    if arms_filter:
        keep = [a for a in arms if any(f.lower() in a[0].lower() for f in arms_filter)]
        if not any(R in a[0] for a in keep):
            keep = [a for a in arms if R in a[0]] + keep
        arms = keep
    ref = next((a for a, _ in arms if R in a), arms[0][0])
    out = paths.results_dir(study)
    ctx = ctx or Context(workers)
    log(f"== {study}: {title} -- {len(arms)} arms x {len(seeds)} seeds, {ctx.workers} workers, "
        f"pool {len(ctx.pool)} images ({'hash-checked' if ctx.pool.checked else 'not hash-checked'})")
    all_rows, metas, skipped = [], {}, {}
    for arm, ov in arms:
        cfg = dict(REF, **(overrides or {}), **ov)
        for s in seeds:
            done = part_file(cfg, s, "dev")
            if done.exists() and not force:
                part = json.loads(done.read_text(encoding="utf-8"))
                for r in part["rows"]:
                    r["study"], r["arm"] = study, arm
                log(f"  {arm} / seed {s}: same configuration already run, read back")
            else:
                log(f"  {arm} / seed {s} ...")
                t0 = time.perf_counter()
                try:
                    rows, meta, _, _ = run_seed(ctx, study, arm, cfg, s)
                except SystemExit as e:              # e.g. an optional package is missing
                    if arm == ref:
                        raise
                    log(f"  SKIPPED {arm}: {e}")
                    skipped[arm] = str(e)
                    break
                meta["arm_seconds"] = round(time.perf_counter() - t0, 1)
                part = {"rows": rows, "meta": meta, "cfg": cfg}
                mc.write_json(done, part)
                e = np.mean([r["E"] for r in rows]) if rows else float("nan")
                log(f"    E {e:.4f}  (BT.709 {np.mean([r['E_bt709'] for r in rows]):.4f}, "
                    f"ceiling {np.mean([r['E_ceiling'] for r in rows]):.4f})  {meta['arm_seconds']} s")
            all_rows += part["rows"]
            metas.setdefault(arm, part["meta"])
        if arm in skipped:
            continue
        if study in ("D1", "D2", "D3", "D4"):
            metas[arm]["cue_ms"] = cue_ms(ctx, mc.parse_cues(cfg["cues"]))
        if study == "D7":
            metas[arm]["screen_ms"] = screen_ms(ctx, cfg)
        if cfg["selector"] in HIST_SELECTORS and metas[arm].get("selector_cpu_ms") is not None:
            # the histogram is part of these selectors' cost: measured here, added once
            metas[arm]["feature_ms"] = feature_ms(ctx, cfg)
            metas[arm]["selector_cpu_ms"] = metas[arm]["selector_cpu_ms"] + metas[arm]["feature_ms"]
    table, seed_means = summarise(all_rows, [a for a, _ in arms if a not in skipped], ref)
    mc.write_rows(out / "per_image.csv", all_rows)
    mc.write_rows(out / "seed_means.csv", seed_means)
    mc.write_rows(out / "table.csv", table)
    mc.write_json(out / "meta.json", {"study": study, "title": title, "seeds": seeds, "reference": ref,
                                      "arms": {a: metas.get(a) for a, _ in arms}, "skipped": skipped,
                                      "pool": ctx.pool.key,
                                      "written": time.strftime("%Y-%m-%d %H:%M")})
    write_markdown(out / "table.md", study, title, table, metas, ref)
    if skipped:
        with open(out / "table.md", "a", encoding="utf-8") as fh:
            fh.write("\nSkipped arms: " + "; ".join(f"{a} ({r})" for a, r in skipped.items()) + "\n")
    log(f"== {study} done -> {paths.rel(out)}\\table.md")
    for t in table:
        log(f"   {t['arm']:<45s} E {t['E']:.4f} ± {fmt(t['E_sd'])}   "
            f"p(image,Holm) {fmt(t.get('p_image_holm'), 4) or '-'}")
    return table


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", help=f"one of {', '.join(STUDIES)}")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--arms", default="", help="comma list of words that pick arms (reference always kept)")
    ap.add_argument("--workers", default="auto")
    ap.add_argument("--force", action="store_true", help="recompute finished arm/seed pairs")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list or not a.study:
        for k, (t, arms) in STUDIES.items():
            print(f"{k:5s} {t}")
            for arm, ov in arms:
                print(f"        - {arm}   {ov if ov else ''}")
        return
    run_study(a.study, a.seeds, PLAN.workers, [w for w in a.arms.split(",") if w], a.force)


if __name__ == "__main__":
    main()
