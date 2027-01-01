"""downstream_posthoc.py -- why does Flowers-102 lose accuracy? (post hoc)

Phase B found the frozen method 9.3 and 12.7 points below BT.709 on Flowers-102. Two things vary
from picture to picture in the method: the chosen weighting, and the direction of the chroma axis.
Each arm removes one of them:

    lite         the frozen RGB-only variant: the weighting still varies, there is no chroma axis
    fixed        ONE prototype for the whole dataset: the weighting is constant, the axis still turns.
                 It is the prototype the frozen method picks most often on the dataset's TRAINING
                 pictures (validation and test pictures are not looked at)
    fixed_lite   the same for the RGB-only variant: nothing varies from picture to picture
Two further checks:
    --few 10     UCM and AID trained on only 10 pictures per class, as Flowers-102 is. If scarce
                 training data is what makes the changing grey harmful, the loss must appear here too
    lu_rt_brief  Lu et al.'s real-time method in its brief-text form. the main recognition runs has only the code form;
                 the brief form scores higher on the test sets, so it gets its rows here

Same pictures, splits, classifiers, seeds and training as downstream.py. Written after the test
accuracies were known, so it explains a result; it does not choose or change the method.

    python src/downstream_posthoc.py                                         # all four arms on Flowers-102
    python src/downstream_posthoc.py --datasets UCM AID
    python src/downstream_posthoc.py --datasets UCM AID --few 10
Writes results/DOWNSTREAM_POSTHOC/ (runs/*.json, resumable; choices.csv; table.csv, table.md).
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

import numpy as np                                # noqa: E402

import downstream as dn                           # noqa: E402
import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import stats_tools as stt                         # noqa: E402

ARMS = {"lite": "RGB-only variant", "fixed": "One fixed prototype (R, G, B + chroma cue)",
        "fixed_lite": "One fixed prototype (R, G, B)", "lu_rt_brief": "Lu RT (brief text)"}
FEW_ARMS = ["bt709", "proposed", "lite", "fixed", "fixed_lite"]     # with few pictures the two references are trained too
NAMES = dict(ARMS, proposed="Frozen method", bt709="BT.709")
_D = {}


def npz_of(arm):
    return str(paths.FROZEN / ("final_np.npz" if arm == "fixed" else "lite_np.npz"))


def _dec(npz):
    if npz not in _D:
        import pipeline
        _D[npz] = pipeline.Decolorizer.load(npz)
    return _D[npz]


def _pick_job(a):
    f, idx, npz = a
    X = np.load(f, mmap_mode="r")
    return [int(_dec(npz).select(np.asarray(X[i]))) for i in idx]


def _grey_job(a):
    """uint8 greys of a block of pictures; j = None: the method's own choice per picture."""
    f, idx, npz, j = a
    import pipeline
    X, d, out = np.load(f, mmap_mode="r"), _dec(npz), []
    for i in idx:
        im = np.asarray(X[i])
        g = d(im) if j is None else pipeline.fuse(d.cues(im), d.w[j])
        out.append(np.clip(np.floor(np.asarray(g, float) * 255 + 0.5), 0, 255).astype(np.uint8))       # as downstream.py
    return np.stack(out)


def blocks(idx, n=32):
    idx = [int(i) for i in idx]
    return [idx[a:a + n] for a in range(0, len(idx), n)]


def pictures(ds, arm, items, workers):
    """(N, 256, 256) greys of one arm, made from the same colour pictures as downstream.py (cached)."""
    key = mc.list_key([p for p, _, _ in items])
    rgb = paths.RUN_CACHE / f"down_{ds}_rgb_{key}.npy"
    dn.cached(ds, "rgb", items, paths.FROZEN / "final_np.npz", workers)
    if arm not in ("lite", "fixed", "fixed_lite"):        # the same greys as the main recognition runs, or Lu RT's brief form
        return dn.cached(ds, arm, items, paths.FROZEN / "final_np.npz", workers), None
    npz, j, info = npz_of(arm), None, None
    if arm.startswith("fixed"):
        tr = [k for k, (_, _, s) in enumerate(items) if s == "train"]
        picks = np.concatenate([np.array(p) for p in mc.pmap(_pick_job, [(str(rgb), b, npz) for b in blocks(tr)], workers, f"{ds}/{arm} choice")])
        cnt = np.bincount(picks, minlength=len(_dec(npz).w))
        j = int(np.argmax(cnt))
        info = {"dataset": ds, "arm": arm, "prototype": j, "share_of_training_pictures_pct": 100 * cnt[j] / len(tr),
                "prototypes_used_on_training_pictures": int((cnt > 0).sum()), "training_pictures": len(tr),
                "weights": " ".join(f"{v:+.3f}" for v in _dec(npz).w[j])}
    f = paths.RUN_CACHE / f"down_{ds}_{arm}{'' if j is None else j}_{key}_{mc.file_sha(npz)}.npy"
    if not f.exists():
        tmp = f.with_suffix(".part.npy")
        arr = np.lib.format.open_memmap(tmp, "w+", np.uint8, (len(items), 256, 256))
        bl = blocks(range(len(items)))
        for b, x in zip(bl, mc.pmap(_grey_job, [(str(rgb), b, npz, j) for b in bl], workers, f"{ds}/{arm}")):
            arr[b[0]:b[-1] + 1] = x
        arr.flush()
        del arr
        tmp.replace(f)
    return np.load(f, mmap_mode="r"), info


def check_same_pictures(ds, items):
    """The colour cache put through the frozen method must give downstream.py's own cached greys."""
    key = mc.list_key([p for p, _, _ in items])
    npz = paths.FROZEN / "final_np.npz"
    old = paths.RUN_CACHE / f"down_{ds}_proposed_{key}_{mc.file_sha(npz)}.npy"
    rgb = paths.RUN_CACHE / f"down_{ds}_rgb_{key}.npy"
    if old.exists() and rgb.exists():
        idx = list(range(0, len(items), max(1, len(items) // 16)))
        if not np.array_equal(_grey_job((str(rgb), idx, str(npz), None)), np.load(old, mmap_mode="r")[idx]):
            raise SystemExit(f"{ds}: the cached pictures of Phase B are not reproduced; stopping before any training")
        print(f"  {ds}: Phase B's greys reproduced on {len(idx)} pictures")


def few_items(items, n, seed):
    """The same list with only n training pictures per class kept (the others are marked 'unused')."""
    rng = np.random.default_rng(5000 + seed)
    tr = {}
    for k, (_, lab, part) in enumerate(items):
        if part == "train":
            tr.setdefault(lab, []).append(k)
    keep = {int(k) for lab in sorted(tr) for k in rng.permutation(tr[lab])[:n]}
    return [(p, lab, part if part != "train" or k in keep else "unused") for k, (p, lab, part) in enumerate(items)]


def summarise(runs, main_runs, out):
    R = {}
    for r in runs + main_runs:
        R.setdefault((r["dataset"], r["classifier"], r["method"]), {})[r["seed"]] = r
    names = sorted({r["dataset"] for r in runs}, key=lambda d: ("-" in d, [x for x in ("Flowers102", "UCM", "AID")].index(d.split("-")[0])))
    rows, tests, ptests = [], [], []
    for ds in names:
        for clf in dn.CLASSIFIERS:
            for arm in (["proposed"] if "-" in ds else []) + list(ARMS):
                A = R.get((ds, clf, arm))
                if not A:
                    continue
                v = [A[s]["test_acc"] * 100 for s in sorted(A)]
                row = {"dataset": ds, "classifier": dn.CLASSIFIERS[clf], "arm": NAMES[arm], "mean": float(np.mean(v)),
                       "sd": float(np.std(v, ddof=1)) if len(v) > 1 else float("nan"), "seeds": len(v), "n_train": A[min(A)]["n_train"]}
                for o in ("proposed", "bt709"):
                    B = R.get((ds, clf, o), {})
                    if B:
                        row[f"{o}_mean"] = float(np.mean([B[s]["test_acc"] * 100 for s in sorted(B)]))
                    c = sorted(set(A) & set(B))
                    if len(c) > 1 and o != arm:
                        t = stt.seed_compare([A[s]["test_acc"] * 100 for s in c], [B[s]["test_acc"] * 100 for s in c])
                        row[f"delta_vs_{o}"], row[f"p_vs_{o}"] = t["mean_diff"], t["p"]
                        tests.append((len(rows), o, t["p"]))
                        row[f"picture_p_vs_{o}"] = dn.picture_p(A, B)[0]
                        ptests.append((len(rows), o, row[f"picture_p_vs_{o}"]))
                rows.append(row)
    for T, key in ((tests, "p_holm_vs_"), (ptests, "picture_p_holm_vs_")):
        for (k, o, _), p in zip(T, stt.holm([t[2] for t in T])):
            rows[k][key + o] = float(p)
    if not rows:
        return
    fields = list(dict.fromkeys(k for r in rows for k in r))
    mc.write_rows(out / "table.csv", rows, fields)
    nan = float("nan")
    num = lambda v, f: format(v, f) if np.isfinite(v) else "—"
    pv = lambda v: stt.fmt_p(v) if np.isfinite(v) else "—"
    L = ["# Downstream diagnostics (post hoc)", "", f"_downstream_posthoc.py, {time.strftime('%d %b %Y %H:%M')}. Test accuracy (%) at the best-validation epoch, mean ± sd over "
         "seeds; deltas in percentage points (arm minus other); p over seeds = paired t; p per picture = Wilcoxon on each test picture's share of seeds classified correctly; "
         "each kind of p Holm-corrected over this table. A name ending in -10 = trained on 10 pictures per class, same validation and test pictures. Designed after Phase B's "
         "result was known: it explains that result and changes nothing in the method._", "",
         "| Dataset | Training pictures | Classifier | Arm | Accuracy | Frozen method | BT.709 | Arm - frozen | p over seeds | p per picture | Arm - BT.709 | p over seeds | p per picture | Seeds |",
         "|" + "---|" * 14]
    for r in rows:
        g = lambda k: r.get(k, nan)
        L.append(f"| {r['dataset']} | {r['n_train']} | {r['classifier']} | {r['arm']} | {r['mean']:.2f} ± {num(r['sd'], '.2f')} | {num(g('proposed_mean'), '.2f')} | {num(g('bt709_mean'), '.2f')} | "
                 f"{num(g('delta_vs_proposed'), '+.2f')} | {pv(g('p_holm_vs_proposed'))} | {pv(g('picture_p_holm_vs_proposed'))} | "
                 f"{num(g('delta_vs_bt709'), '+.2f')} | {pv(g('p_holm_vs_bt709'))} | {pv(g('picture_p_holm_vs_bt709'))} | {r['seeds']} |")
    f = out / "choices.json"
    if f.exists():
        L += ["", "Fixed prototypes (the most frequent choice on the training pictures):", "", "| Dataset | Split | Arm | Prototype | Chosen on (% of training pictures) | Prototypes used on them | Weights |", "|---|---|---|---|---|---|---|"]
        L += [f"| {c['dataset']} | {c['split']} | {ARMS[c['arm']]} | {c['prototype']} | {c['share_of_training_pictures_pct']:.1f} | {c['prototypes_used_on_training_pictures']} | {c['weights']} |"
              for c in json.loads(f.read_text(encoding="utf-8")).values()]
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=["Flowers102"])
    ap.add_argument("--arms", nargs="+", default=None, choices=list(NAMES))
    ap.add_argument("--few", type=int, default=0, help="keep only N training pictures per class")
    ap.add_argument("--classifiers", nargs="+", default=list(dn.CLASSIFIERS))
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    if a.arms is None:
        a.arms = FEW_ARMS if a.few else list(ARMS)
    out = paths.results_dir("DOWNSTREAM_POSTHOC")
    ch_f = out / "choices.json"
    for ds in a.datasets:
        for seed in a.seeds:
            items = sorted(dn.split_items(ds, seed))
            key = mc.list_key([p for p, _, _ in items])
            if seed == a.seeds[0]:
                check_same_pictures(ds, items)
            name = f"{ds}-{a.few}" if a.few else ds
            used = few_items(items, a.few, seed) if a.few else items      # the fixed prototype still comes from the full training split
            for arm in a.arms:
                X = None
                for clf in a.classifiers:
                    f = out / "runs" / f"{name}_{arm}_{clf}_s{seed}_{key}.json"
                    if f.exists():
                        continue
                    if X is None:
                        X, info = pictures(ds, arm, items, PLAN.workers)
                        X = np.asarray(X)
                        if info:
                            ch = json.loads(ch_f.read_text(encoding="utf-8")) if ch_f.exists() else {}
                            ch[f"{ds}/{arm}" + ("" if ds == "Flowers102" else f"/s{seed}")] = dict(info, split="official" if ds == "Flowers102" else f"seed {seed}")
                            mc.write_json(ch_f, ch)
                    print(f"  {name} / {NAMES[arm]} / {dn.CLASSIFIERS[clf]} / seed {seed}", flush=True)
                    r = dn.run_one(name, arm, clf, seed, used, X, a.epochs)
                    mc.write_json(f, r)
                    print(f"    test {r['test_acc']:.4f} (val {r['val_acc']:.4f}), {r['train_s']} s", flush=True)
    rd = lambda d: [json.loads(p.read_text(encoding="utf-8")) for p in sorted((d / "runs").glob("*.json"))]
    summarise(rd(out), [r for r in rd(paths.RESULTS / "DOWNSTREAM") if r["method"] in ("proposed", "bt709")], out)


if __name__ == "__main__":
    main()
