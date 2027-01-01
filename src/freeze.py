"""freeze.py -- freeze the final method.

THE FROZEN METHOD: the configuration of one
evaluated arm, taken from ablate.py by name so the frozen method is exactly what was measured:

    python src/freeze.py --study A3 --arm "K = 96" --lite

  = RGB + C, affine weights, K = 96 prototypes, k-means codebook with BT.709 as prototype 0,
    selected per frame by Lu et al.'s energy (brief's text); no neural network.
  For each seed the codebook is fitted on ALL 1,670 development images (no held-out part):
    models/
      final_np.npz            seed 0: prototypes + selection rule -- what PC, laptop and Pi run
      final_s<k>_np.npz       seeds 0-4 (the spread of the test-set numbers)
      lite_np.npz, lite_s<k>_np.npz   --lite: the same method without the chroma cue (RGB only)
      manifest.json           configuration, file hashes, pool and target hashes, the arm's
                              development result, date
      FROZEN.md               the same in words

THE PATH WITH A LEARNED SELECTOR (not the released model): without --study/--arm the reference
configuration is trained on the whole development pool, one ViT per seed:

    models/
      final_np.npz            seed 0, numpy selector + codebook: what the PC, laptop and Pi run
      final_s<k>_np.npz       seeds 1-4 (for the spread of the test-set numbers)
      final_s<k>.pt           the PyTorch checkpoints
      final_s<k>_codebook.npz the codebook as 5 columns (R,G,B,MSR,CHROMA), for --ckpt/--codebook
      manifest.json           configuration, file hashes, pool and target hashes, date
      FROZEN.md               the same in words

    python src/freeze.py                                   # the reference (ViT) configuration
    python src/freeze.py --set K=24 --set temp=0.01        # with changes to it

Freezing twice is refused unless --force: the configuration is frozen
BEFORE the test benchmarks are scored, and scored once.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv)

import argparse                                   # noqa: E402
import json                                       # noqa: E402
import shutil                                     # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import ablate                                     # noqa: E402
import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402


def parse_sets(items):
    out = {}
    for it in items:
        k, v = it.split("=", 1)
        if k not in ablate.REF:
            raise SystemExit(f"unknown setting {k}; choose from {', '.join(ablate.REF)}")
        ref = ablate.REF[k]
        out[k] = (v.lower() in ("1", "true", "yes")) if isinstance(ref, bool) else type(ref)(v) if ref is not None else v
    return out


ENERGY_RULES = ("lu_brief", "lu_brief_clip", "lu_code", "lu_code_clip")
# Settings of a configuration that only the learned selector reads; under Lu's energy no network is
# trained, so they stay in the configuration (its key and hash) but do nothing.
UNUSED_UNDER_ENERGY = ("selector", "thumb", "patch", "dim", "depth", "heads", "formulation", "target", "temp",
                       "loss", "lr", "epochs", "bs", "aug", "infer")


def arm_config(study, arm):
    """The configuration of one arm of ablate.py, by exact name (or by name without ' (reference)')."""
    if study not in ablate.STUDIES:
        raise SystemExit(f"unknown study {study}; ablate.py has {', '.join(ablate.STUDIES)}")
    arms = ablate.STUDIES[study][1]
    hit = [o for n, o in arms if n == arm or n.replace(" (reference)", "") == arm]
    if len(hit) != 1:
        raise SystemExit(f"arm {arm!r} not found once in {study}; its arms: " + "; ".join(n for n, _ in arms))
    return dict(ablate.REF, **hit[0])


def dev_result(study, arm):
    """The arm's development-pool row from results/<study>/table.csv (for the manifest), if present."""
    f = paths.RESULTS / study / "table.csv"
    if not f.exists():
        return None
    import csv
    with open(f, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("arm") == arm or r.get("arm", "").replace(" (reference)", "") == arm:
                keep = ("E", "E_sd", "CCPR", "CCFR", "CCPR_iso", "OOR", "E_bt709", "gain_vs_bt709_pct", "selector_cpu_ms")
                return {k: r[k] for k in keep if k in r}
    return None


def nearest_measured(study, cfg):
    """The study's arm whose settings equal cfg except perhaps K, closest in K, with its
    development row -- so the manifest says honestly what was and was not measured."""
    best = None
    for n, o in ablate.STUDIES.get(study, ("", []))[1]:
        full = dict(ablate.REF, **o)
        if all(full.get(k) == v for k, v in cfg.items() if k != "K"):
            d = abs(int(full.get("K", 0)) - int(cfg.get("K", 0)))
            if best is None or d < best[0]:
                best = (d, n.replace(" (reference)", ""), full.get("K"))
    if best is None:
        return {"arm": None, "exact": False, "note": f"no arm of {study} has these settings; not measured"}
    return {"arm": best[1], "K": best[2], "exact": best[0] == 0, **(dev_result(study, best[1]) or {})}


def freeze_energy(ctx, cfg, seeds, out, prefix):
    """Codebook on all development images per seed + the selection rule -> <prefix>_s<k>_np.npz."""
    files = {}
    for s in seeds:
        print(f"{prefix} seed {s}: codebook on all {len(ctx.pool)} development images ...", flush=True)
        cues, T, tr, te, CB, cb_file = ablate.get_codebook(ctx, cfg, s, "all")
        P, p5 = np.asarray(CB["protos"], float), np.asarray(CB["protos5"], float)
        if p5.size == 0:
            raise SystemExit("this cue bank cannot run in pipeline.py (INVCHROMA)")
        if not np.allclose(P[0], mc.bt709_weights(cues)):
            raise SystemExit("prototype 0 is not BT.709: the pipeline's fallback for flat frames needs it")
        npz = out / f"{prefix}_s{s}_np.npz"
        np.savez(npz, protos=p5, protos_cues=P, cues=np.array(cues), _rule=np.array(cfg["virtual"]),
                 _cap=np.array(-1.0 if cfg.get("cap") is None else float(cfg["cap"])),
                 _config=np.array(json.dumps(cfg, sort_keys=True)), _config_key=np.array(mc.config_key(cfg)))
        files[s] = {"npz": paths.rel(npz), "npz_sha": mc.file_sha(npz), "codebook": paths.rel(cb_file),
                    "K": int(len(P)), "params": 0,
                    "out_of_range_weights": int(np.sum(np.any((P < 0) | (P > 1), axis=1)))}
    shutil.copyfile(out / f"{prefix}_s{seeds[0]}_np.npz", out / f"{prefix}_np.npz")
    cues, T = ctx.targets(cfg)
    return files, {"targets": paths.rel(T["file"]), "targets_sha": T["sha"],
                   "deployed": f"models/{prefix}_np.npz (= seed {seeds[0]})",
                   "deployed_file": paths.rel(out / f"{prefix}_np.npz"),
                   "deployed_sha": mc.file_sha(out / f"{prefix}_np.npz")}


def main_energy(a, out):
    cfg = dict(arm_config(a.study, a.arm), **parse_sets(a.set))
    if cfg.get("virtual") not in ENERGY_RULES:
        raise SystemExit(f"arm {a.arm!r} does not select with Lu's energy (virtual={cfg.get('virtual')!r})")
    if cfg["constraint"] in mc.STRETCHED:
        raise SystemExit("pipeline.py runs clipped fusion; a stretched constraint needs a pipeline change first")
    ctx = ablate.Context(PLAN.workers)
    files, info = freeze_energy(ctx, cfg, a.seeds, out, "final")
    man = {"frozen_on": time.strftime("%Y-%m-%d %H:%M"), "method": "energy",
           "selection": {"rule": cfg["virtual"], "cap": cfg.get("cap"), "network": None},
           "arm": {"study": a.study, "name": a.arm, "development_result": dev_result(a.study, a.arm)},
           "config": cfg, "seeds": files, **info, "dev_pool_key": ctx.pool.key,
           "dev_pool_images": len(ctx.pool), "test_images_used": 0,
           "unused_settings": [k for k in UNUSED_UNDER_ENERGY if k in cfg]}
    if a.lite:
        lcfg = dict(cfg, cues="R,G,B")
        lfiles, linfo = freeze_energy(ctx, lcfg, a.seeds, out, "lite")
        man["lite"] = {"what": "the frozen method without the chroma cue (RGB only); every other setting identical",
                       "config": lcfg, "development_result": nearest_measured(a.study, lcfg),
                       "seeds": lfiles, **linfo}
    mc.write_json(out / "manifest.json", man)
    s0 = a.seeds[0]
    dr = man["arm"]["development_result"] or {}
    lines = ["# Frozen configuration", "", f"Frozen on: {man['frozen_on']}",
             f"Method: the configuration of arm '{a.arm}' of study {a.study} (ablate.py), codebook refitted on all "
             f"{len(ctx.pool)} development images; selection by Lu et al.'s energy ({cfg['virtual']}), no neural network",
             f"Development result of that arm (held-out images, 5 seeds): E {dr.get('E', '?')}, "
             f"gain vs BT.709 {dr.get('gain_vs_bt709_pct', '?')} %",
             f"Deployed file: {man['deployed']}, sha256 {man['deployed_sha']}",
             f"Prototypes: K = {files[s0]['K']} ({files[s0]['out_of_range_weights']} with a weight outside [0, 1]); "
             f"codebook {files[s0]['codebook']}"]
    if a.lite:
        lines.append(f"Lite variant (RGB only): {man['lite']['deployed']}, sha256 {man['lite']['deployed_sha']}")
        ld = man["lite"]["development_result"]
        lines.append(f"Lite variant, development result: " + (
            f"measured at exactly this setting (arm '{ld['arm']}'), E {ld.get('E', '?')}" if ld.get("exact") else
            f"not measured at K = {lcfg.get('K')}; nearest measured arm '{ld['arm']}' (K = {ld.get('K')}), "
            f"E {ld.get('E', '?')}" if ld.get("arm") else ld["note"]))
    lines += [f"Development pool: {len(ctx.pool)} images (key {ctx.pool.key}); test images used: 0",
              "Settings not used by this method (no network is trained; they stay only because the configuration "
              "key includes them): " + ", ".join(man["unused_settings"]), "",
              "| Setting | Value |", "|---|---|"] + [f"| {k} | {v} |" for k, v in cfg.items()]
    (out / "FROZEN.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:8]))
    print(f"frozen -> {paths.rel(out)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--study", default=None, help="freeze the configuration of an arm of this study (e.g. A3)")
    ap.add_argument("--arm", default=None, help='the arm, by name (e.g. "K = 96")')
    ap.add_argument("--lite", action="store_true", help="also freeze the same method without the chroma cue")
    ap.add_argument("--set", action="append", default=[], help="key=value change to the reference config")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--workers", default="auto")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    import selectors_v2 as sv
    out = paths.ensure(paths.FROZEN)
    if (out / "manifest.json").exists() and not a.force:
        raise SystemExit(f"{paths.rel(out)} already holds a frozen model. Use --force only "
                         f"if the configuration really changed, and report it.")
    if (a.study is None) != (a.arm is None):
        raise SystemExit("give --study and --arm together")
    if a.study:
        return main_energy(a, out)
    if a.lite:
        raise SystemExit("--lite is for the energy method (--study/--arm)")
    cfg = dict(ablate.REF, **parse_sets(a.set))
    if cfg["selector"] != "vit" or cfg["formulation"] != "select":
        raise SystemExit("only the ViT selection model can be deployed (numpy export)")
    if cfg["constraint"] in mc.STRETCHED or cfg["infer"] != "argmax":
        raise SystemExit("pipeline.py runs clipped fusion with one prototype per frame; this configuration "
                         "needs a change of pipeline.py first")
    ctx = ablate.Context(PLAN.workers)
    files = {}
    for s in a.seeds:
        print(f"seed {s}: training on all {len(ctx.pool)} development images ...")
        pt = out / f"final_s{s}.pt"
        rows, meta, fitted, CB = ablate.run_seed(ctx, "FREEZE", "final", cfg, s, split="all", save_model=pt)
        p5 = CB["protos5"]
        if p5.size == 0:
            raise SystemExit("this cue bank cannot run in pipeline.py (INVCHROMA)")
        npz = out / f"final_s{s}_np.npz"
        sv.export_numpy(fitted, p5, npz, mc.config_key(cfg))
        cb5 = out / f"final_s{s}_codebook.npz"           # 5-column codebook for the PyTorch paths
        np.savez_compressed(cb5, protos=p5, cues=np.array(mc.parse_cues(cfg["cues"])))
        files[s] = {"pt": paths.rel(pt), "npz": paths.rel(npz), "npz_sha": mc.file_sha(npz),
                    "codebook5": paths.rel(cb5),
                    "codebook": meta["codebook"], "K": meta["K"], "params": meta["params"]}
    shutil.copyfile(out / f"final_s{a.seeds[0]}_np.npz", out / "final_np.npz")
    cues, T = ctx.targets(cfg)
    man = {"frozen_on": time.strftime("%Y-%m-%d %H:%M"), "config": cfg, "seeds": files,
           "deployed": "models/final_np.npz (= seed %d)" % a.seeds[0],
           "deployed_sha": mc.file_sha(out / "final_np.npz"), "dev_pool_key": ctx.pool.key,
           "dev_pool_images": len(ctx.pool), "targets": paths.rel(T["file"]), "targets_sha": T["sha"],
           "test_images_used": 0}
    mc.write_json(out / "manifest.json", man)
    changed = {k: v for k, v in cfg.items() if ablate.REF.get(k) != v}
    lines = ["# Frozen configuration", "", f"Frozen on: {man['frozen_on']}",
             f"Deployed file: models/final_np.npz, sha256 {man['deployed_sha']}",
             f"Codebook (seed {a.seeds[0]}): {files[a.seeds[0]]['codebook']}, K = {files[a.seeds[0]]['K']}",
             f"Selector parameters: {files[a.seeds[0]]['params']}",
             f"Changes from the reference configuration: {changed if changed else 'none'}",
             f"Development pool: {len(ctx.pool)} images (key {ctx.pool.key}); test images used: 0", "",
             "| Setting | Value |", "|---|---|"] + [f"| {k} | {v} |" for k, v in cfg.items()]
    (out / "FROZEN.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"frozen -> {paths.rel(out)} (deployed: final_np.npz, sha {man['deployed_sha']})")


if __name__ == "__main__":
    main()
