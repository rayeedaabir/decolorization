"""generalize.py -- generalization tests G1 and G2.

G1  leave-one-source-out. For each source (UCM, AID, DIV2K): codebook and selector are
    built from the OTHER two sources only, then scored on every image of the held-out
    source. "In-source" = the same configuration trained on the usual 75/25 split, scored
    on the same images where they were held out. Pass condition (pre-registered): beats
    BT.709 with p < 0.05 after Holm in every fold.
        python src/generalize.py --test G1
     G1 ran on the reference model (learned selector) before the freeze. The same test for the frozen
     method, same folds, images, seeds and pass condition (post hoc) -> results/G1F:
        python src/generalize.py --test G1 --final
G2  per-dataset gap to the oracle. Development rows: from the in-source runs, by source.
    Test rows (Color250, Cadik, Kodak-24): only AFTER freezing (freeze.py); the test
    images' oracle is computed for this analysis only (targets/analysis_only/) and never
    used for training or for any choice.
        python src/generalize.py --test G2                 # development rows
        python src/generalize.py --test G2 --frozen        # + the three test sets (after freeze)

Both accept --set key=value (same as freeze.py) to test the final configuration instead
of the reference. Results: results/G1/, results/G2/.
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv)

import argparse                                   # noqa: E402
import json                                       # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import ablate                                     # noqa: E402
import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import stats_tools as stt                         # noqa: E402
from freeze import parse_sets                     # noqa: E402

TEST_SETS = {"Color250": "data\\color250_rgb\\", "Cadik": "data\\cadik_rgb\\", "Kodak-24": "data\\kodak\\"}


def run_split(ctx, name, cfg, seeds, split, out, force=False):
    rows = []
    for s in seeds:
        f = ablate.part_file(cfg, s, split)
        if f.exists() and not force:
            part = json.loads(f.read_text(encoding="utf-8"))
            for r in part["rows"]:
                r["arm"] = name
        else:
            print(f"  {name} / seed {s} ({split}) ...", flush=True)
            r, meta, _, _ = ablate.run_seed(ctx, out.name, name, cfg, s, split=split)
            part = {"rows": r, "meta": meta}
            mc.write_json(f, part)
        rows += part["rows"]
    return rows


def per_image(rows, key="E"):
    d = {}
    for r in rows:
        d.setdefault(r["image"], []).append(r[key])
    return {k: float(np.mean(v)) for k, v in d.items()}


def g1(ctx, cfg, seeds, force, name="G1"):
    out = paths.results_dir(name)
    insrc = run_split(ctx, "in-source", cfg, seeds, "dev", out, force)
    table, tests = [], []
    for held in mc.SOURCES:
        rows = run_split(ctx, f"held-out {held}", cfg, seeds, f"loso:{held}", out, force)
        o = per_image(rows)
        bt = per_image(rows, "E_bt709")
        ce, orc, sg = per_image(rows, "E_ceiling"), per_image(rows, "E_oracle"), per_image(rows, "E_single")
        ins = per_image([r for r in insrc if r["source"] == held])
        imgs = sorted(o)
        x, b = np.array([o[i] for i in imgs]), np.array([bt[i] for i in imgs])
        c_bt = stt.paired_compare(x, b)
        paired = sorted(set(ins) & set(o))
        c_in = stt.paired_compare(np.array([ins[i] for i in paired]), np.array([o[i] for i in paired]))
        seedE = [np.mean([r["E"] for r in rows if r["seed"] == s]) for s in seeds]
        oracle = np.mean([orc[i] for i in imgs])
        table.append({"held_out": held, "n": len(imgs), "trained_on": "+".join(s for s in mc.SOURCES if s != held),
                      "E_bt709": b.mean(), "E_single": np.mean([sg[i] for i in imgs]),
                      "E_out": x.mean(), "E_out_sd_seeds": float(np.std(seedE, ddof=1)) if len(seeds) > 1 else float("nan"),
                      "E_in_paired": c_in["mean_a"], "E_out_paired": c_in["mean_b"], "n_paired": c_in["n"],
                      "drop_in_minus_out": c_in["mean_diff"], "p_drop": c_in["p"],
                      "E_ceiling": np.mean([ce[i] for i in imgs]), "E_oracle": oracle,
                      "share_of_oracle_gain_pct": 100 * (x.mean() - b.mean()) / max(1e-12, oracle - b.mean()),
                      "p_vs_bt709": c_bt["p"], "r_vs_bt709": c_bt["r"]})
        tests.append(c_bt["p"])
    for t, p in zip(table, stt.holm(tests)):
        t["p_vs_bt709_holm"] = float(p)
        t["pass"] = bool(t["E_out"] > t["E_bt709"] and p < 0.05)
    mc.write_rows(out / "table.csv", table)
    L = ["# G1 -- leave-one-source-out" if name == "G1" else "# G1F -- leave-one-source-out, the frozen method (post hoc)", "",
         f"_generalize.py, {time.strftime('%d %b %Y %H:%M')}; seeds {seeds}; 256x256, full metric. "
         f"Out-of-source E = mean over seeds per image, then over images. In-source vs out-of-source is "
         f"paired on the images that were held out in the usual split._", "",
         "| Held-out source (n) | Trained on | BT.709 E | Best single E | Realized E out-of-source (± sd seeds) | "
         "Realized E in-source (paired) | Drop (in - out) [p] | Ceiling E | Oracle E | Share of oracle gain kept | "
         "p vs BT.709 (Holm) | r | Pass |", "|" + "---|" * 13]
    for t in table:
        L.append(f"| {t['held_out']} ({t['n']}) | {t['trained_on']} | {t['E_bt709']:.4f} | {t['E_single']:.4f} | "
                 f"{t['E_out']:.4f} ± {t['E_out_sd_seeds']:.4f} | {t['E_in_paired']:.4f} (n={t['n_paired']}) | "
                 f"{t['drop_in_minus_out']:+.4f} [{stt.fmt_p(t['p_drop'])}] | {t['E_ceiling']:.4f} | "
                 f"{t['E_oracle']:.4f} | {t['share_of_oracle_gain_pct']:.1f} % | {stt.fmt_p(t['p_vs_bt709_holm'])} | "
                 f"{t['r_vs_bt709']:.3f} | {'yes' if t['pass'] else 'NO'} |")
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return insrc


def g2_rows(name, rows):
    o, bt = per_image(rows), per_image(rows, "E_bt709")
    ce, orc = per_image(rows, "E_ceiling"), per_image(rows, "E_oracle")
    t1 = [r["top1"] for r in rows if r["top1"] >= 0]
    imgs = sorted(o)
    share = [(o[i] - bt[i]) / (orc[i] - bt[i]) for i in imgs if orc[i] - bt[i] > 1e-9]
    m = lambda d: float(np.mean([d[i] for i in imgs]))
    return {"dataset": name, "n": len(imgs), "E_bt709": m(bt), "E": m(o), "E_ceiling": m(ce), "E_oracle": m(orc),
            "quantization_gap": m(orc) - m(ce), "selection_gap": m(ce) - m(o),
            "share_of_oracle_gain_pct": 100 * (m(o) - m(bt)) / max(1e-12, m(orc) - m(bt)),
            "top1_pct": 100 * float(np.mean(t1)) if t1 else float("nan"), "_share": share}


def score_frozen_on_test(cfg, workers):
    """Test rows of G2: frozen codebook + selection on the three test sets (analysis only).
    Energy method: Lu's energy picks among the frozen prototypes, as in pipeline.py."""
    man = json.loads((paths.FROZEN / "manifest.json").read_text(encoding="utf-8"))
    if man.get("method") == "energy":
        return _score_frozen_energy(cfg, workers, man)
    import torch
    import selectors_v2 as sv
    excl = mc.read_list(paths.SPLITS / "exclude_test_benchmarks.txt")
    test_paths = [l.split("\t", 1)[1].strip() for l in excl if "\t" in l]
    out = {}
    for name, prefix in TEST_SETS.items():
        items = [p for p in test_paths if mc.norm_path(p).startswith(prefix)]
        if not items:
            print(f"  {name}: no images listed in the exclusion manifest -- skipped")
            continue
        pool = mc.Pool(items, f"test_{name}", workers)
        cues = mc.parse_cues(cfg["cues"])
        tf = paths.TARGETS / "analysis_only" / f"t_{mc.cue_tag(cues)}_{name}.csv"
        if not tf.exists():
            import targets_v2
            targets_v2.compute_targets(pool, cues, tf, workers)
        T = mc.load_targets(tf, pool, cues)
        rows = []
        for s, info in man["seeds"].items():
            cb = np.load(paths.ROOT / info["codebook"], allow_pickle=True)
            protos = cb["protos"]
            S = mc.score_protos(pool, cues, protos, np.arange(len(pool)), np.arange(len(pool)), workers, f"{name} s{s}")
            ck = torch.load(paths.ROOT / info["pt"], map_location="cpu", weights_only=False)
            model = sv.build_model(ck["cfg"], len(protos))
            model.load_state_dict(ck["state_dict"])
            model.eval()
            fit = sv.TorchFitted(model, ck["cfg"], "cpu", 0.0)
            pred = fit.outputs(pool.thumbs(ck["cfg"]["thumb"])).argmax(1)
            best = np.nanargmax(S["E"], 1)
            for i in range(len(pool)):
                rows.append({"image": pool.paths[i], "seed": int(s), "E": S["E"][i, pred[i]],
                             "E_bt709": T["E_fixed"][i], "E_ceiling": S["E"][i, best[i]],
                             "E_oracle": T["E_oracle"][i], "top1": int(pred[i] == best[i])})
        out[name] = rows
    return out


def _test_pools(workers):
    excl = mc.read_list(paths.SPLITS / "exclude_test_benchmarks.txt")
    test_paths = [l.split("\t", 1)[1].strip() for l in excl if "\t" in l]
    for name, prefix in TEST_SETS.items():
        items = [p for p in test_paths if mc.norm_path(p).startswith(prefix)]
        if not items:
            print(f"  {name}: no images listed in the exclusion manifest -- skipped")
            continue
        yield name, mc.Pool(items, f"test_{name}", workers)


def _score_frozen_energy(cfg, workers, man):
    import lu_rt
    cues = mc.parse_cues(cfg["cues"])
    con = cfg.get("constraint", "simplex")
    out = {}
    for name, pool in _test_pools(workers):
        tf = paths.TARGETS / "analysis_only" / f"t_{mc.cue_tag(cues)}{'' if con == 'simplex' else '_' + con}_{name}.csv"
        if not tf.exists():
            import targets_v2
            targets_v2.compute_targets(pool, cues, tf, workers, constraint=con)
        T = mc.load_targets(tf, pool, cues, con)
        rows = []
        for s, info in man["seeds"].items():
            z = np.load(paths.ROOT / info["npz"], allow_pickle=False)
            protos, rule = np.asarray(z["protos_cues"], float), str(z["_rule"])
            cap = float(z["_cap"]) if float(z["_cap"]) >= 0 else None
            idx = np.arange(len(pool))
            S = mc.score_protos(pool, cues, protos, idx, idx, workers, f"{name} s{s}")
            pred = np.array([lu_rt.select_from_cues(np.asarray(pool.imgs[i]), mc.cue_maps(np.asarray(pool.imgs[i]), cues),
                                                    protos, rule.split("_")[1], clip=rule.endswith("_clip"), cap=cap)
                             for i in idx])
            best = np.nanargmax(S["E"], 1)
            for i in idx:
                rows.append({"image": pool.paths[i], "seed": int(s), "E": S["E"][i, pred[i]],
                             "E_bt709": T["E_fixed"][i], "E_ceiling": S["E"][i, best[i]],
                             "E_oracle": T["E_oracle"][i], "top1": int(pred[i] == best[i])})
        out[name] = rows
    return out


def g2(ctx, cfg, seeds, frozen, force, insrc=None):
    out = paths.results_dir("G2")
    if insrc is None:
        insrc = run_split(ctx, "in-source", cfg, seeds, "dev", paths.results_dir("G1"), force)
    table = [g2_rows(f"{s} (dev held-out)", [r for r in insrc if r["source"] == s]) for s in mc.SOURCES]
    if frozen:
        for name, rows in score_frozen_on_test(cfg, ctx.workers).items():
            table.append(g2_rows(f"{name} (test, 256 px, analysis only)", rows))
    try:
        from scipy.stats import kruskal
        kw = kruskal(*[t["_share"] for t in table[:3]])
        kw_txt = f"Kruskal-Wallis across the three development sources (share of gain per image): H = {kw.statistic:.2f}, p = {stt.fmt_p(kw.pvalue)}."
    except Exception as e:                      # scipy missing
        kw_txt = f"Kruskal-Wallis not computed ({e})."
    for t in table:
        t.pop("_share")
    mc.write_rows(out / "table.csv", table)
    L = ["# G2 -- per-dataset gap to the oracle", "",
         f"_generalize.py, {time.strftime('%d %b %Y %H:%M')}; 256x256, full metric; oracle = max(search, BT.709)._", "",
         "| Dataset (n) | BT.709 E | Realized E | Ceiling E (codebook) | Oracle E | Quantization gap (oracle - ceiling) | "
         "Selection gap (ceiling - realized) | Share of oracle gain kept | Top-1 = best prototype (%) |", "|" + "---|" * 9]
    for t in table:
        L.append(f"| {t['dataset']} ({t['n']}) | {t['E_bt709']:.4f} | {t['E']:.4f} | {t['E_ceiling']:.4f} | "
                 f"{t['E_oracle']:.4f} | {t['quantization_gap']:.4f} | {t['selection_gap']:.4f} | "
                 f"{t['share_of_oracle_gain_pct']:.1f} % | {t['top1_pct']:.1f} |")
    L += ["", kw_txt, "A Friedman test was planned; the datasets hold different images, so the "
          "independent-groups version (Kruskal-Wallis) is the valid one."]
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", required=True, choices=["G1", "G2", "both"])
    ap.add_argument("--frozen", action="store_true", help="G2: also score the frozen model on the test sets")
    ap.add_argument("--final", action="store_true", help="G1 with the frozen method's configuration -> results/G1F")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--workers", default="auto")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = dict(ablate.REF, **parse_sets(a.set))
    if a.final and a.test != "G1":
        raise SystemExit("--final belongs to --test G1 (G2 uses --frozen)")
    if a.frozen or a.final:
        man = json.loads((paths.FROZEN / "manifest.json").read_text(encoding="utf-8"))
        cfg = man["config"]
    ctx = ablate.Context(PLAN.workers)
    insrc = g1(ctx, cfg, a.seeds, a.force, "G1F" if a.final else "G1") if a.test in ("G1", "both") else None
    if a.test in ("G2", "both"):
        g2(ctx, cfg, a.seeds, a.frozen, a.force, insrc)


if __name__ == "__main__":
    main()
