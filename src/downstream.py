"""downstream.py -- downstream recognition with a held-out TEST split.

Two classifiers: MobileNetV3-Large and ResNet-18.
Run after freeze.py: the decolorizer is the frozen, deployed model.

Protocol:
  images: shorter side resized to 256 (INTER_AREA), centre 256x256, decolorized ONCE at that
          size (as a camera frame would be), grey copied to 3 channels; RGB as a colour reference
  train:  random resized crop 224 (scale 0.6-1) + horizontal flip; eval: centre crop 224
  model:  ImageNet-pretrained (torchvision), Adam 5e-4, cross-entropy, 15 epochs, batch 16
  report: TEST accuracy at the epoch with the best VALIDATION accuracy
  splits: UCM and AID 70/15/15 per seed (splits/downstream_*_s<k>.json, no dev-pool image in
          val/test); Flowers-102 official train/val/test (setid.mat), 5 seeds of training
  stats:  per dataset and classifier, paired t-test over seeds (Proposed vs BT.709, vs
          cv2decolor = Lu et al. 2012, vs Lu RT = their real-time method, lu_rt.py),
          Holm over the whole table; per picture, Wilcoxon on each test picture's share of seeds
          classified correctly, Holm over the table. (table.csv also holds
          McNemar's p on the predictions of all seeds pooled. It counts each picture once per seed,
          as if these were different pictures, and is far too small: do not use it.)

    python src/downstream.py                                  # everything (several hours on the GPU)
    python src/downstream.py --datasets Flowers102 --classifiers mnv3l --seeds 0 1

Writes results/DOWNSTREAM/ (runs/*.json resumable, table.csv, table.md).
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv)

import argparse                                   # noqa: E402
import glob                                       # noqa: E402
import json                                       # noqa: E402
import os                                         # noqa: E402
import time                                       # noqa: E402

import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402
import stats_tools as stt                         # noqa: E402

DATASETS = ("UCM", "AID", "Flowers102")
METHODS = {"rgb": "RGB (colour reference)", "bt709": "BT.709", "proposed": "Proposed (frozen)", "cv2decolor": "cv2decolor",
           "lu_rt": "Lu RT (code)"}
COMPARE = ("bt709", "cv2decolor", "lu_rt")          # Proposed is tested against each of these
CLASSIFIERS = {"mnv3l": "MobileNetV3-Large", "resnet18": "ResNet-18"}
_DEC = {}


def flowers_items():
    """(path, label, split) from the official setid.mat, or None if it is missing."""
    root = paths.ROOT / "data" / "Flowers102"
    mats = glob.glob(str(paths.ROOT / "data" / "_flowers_raw" / "**" / "setid.mat"), recursive=True)
    files = sorted(glob.glob(str(root / "class_*" / "*.jpg")))
    if not files:
        raise SystemExit("data/Flowers102 not found")
    if not mats:
        raise SystemExit("setid.mat (official Flowers-102 splits) not found under data/_flowers_raw")
    from scipy.io import loadmat
    m = loadmat(mats[0])
    split = {}
    for key, name in (("trnid", "train"), ("valid", "val"), ("tstid", "test")):
        for i in np.ravel(m[key]):
            split[int(i)] = name
    items = []
    for f in files:
        img_id = int(os.path.basename(f).split("_")[1].split(".")[0])
        label = int(os.path.basename(os.path.dirname(f)).split("_")[1])
        items.append((os.path.relpath(f, paths.ROOT), label, split[img_id]))
    return items


def split_items(ds, seed):
    if ds == "Flowers102":
        return flowers_items()
    # build_splits.py writes {"train": [[path, class], ...], "val": ..., "test": ..., "classes": [...], "seed": k}
    d = json.loads((paths.SPLITS / f"downstream_{ds}_s{seed}.json").read_text(encoding="utf-8"))
    parts = ("train", "val", "test")
    seen = sorted({lab for part in parts for _, lab in d[part]})
    classes = sorted(d.get("classes", seen))
    if classes != seen:
        raise SystemExit(f"downstream_{ds}_s{seed}.json: its 'classes' list does not match the classes in its splits")
    return [(p, classes.index(lab), part) for part in parts for p, lab in d[part]]


def _prep_job(args):
    path, method, npz = args
    import cv2
    from PIL import Image
    with Image.open(mc.abspath(path)) as im:
        rgb = np.asarray(im.convert("RGB"), np.uint8)
    h, w = rgb.shape[:2]
    s = 256 / min(h, w)
    rgb = cv2.resize(rgb, (max(256, round(w * s)), max(256, round(h * s))), interpolation=cv2.INTER_AREA)
    y0, x0 = (rgb.shape[0] - 256) // 2, (rgb.shape[1] - 256) // 2
    rgb = np.ascontiguousarray(rgb[y0:y0 + 256, x0:x0 + 256])
    if method == "rgb":
        return rgb
    if method not in _DEC:
        if method == "proposed":
            import pipeline
            _DEC[method] = pipeline.Decolorizer.load(npz)
        else:
            from decolorizers import get_any
            _DEC[method] = get_any(method)
    g = np.asarray(_DEC[method](rgb), float)
    return np.clip(np.floor(g * 255 + 0.5), 0, 255).astype(np.uint8)


def cached(ds, method, items, npz, workers):
    """uint8 (N,256,256[,3]) for every image of the dataset, decolorized once per method."""
    key = mc.list_key([p for p, _, _ in items]) + ("_" + mc.file_sha(npz) if method == "proposed" else "")
    f = paths.ensure(paths.RUN_CACHE) / f"down_{ds}_{method}_{key}.npy"
    if not f.exists():
        print(f"  [cache] {ds} / {method}: {len(items)} images")
        shape = (len(items), 256, 256, 3) if method == "rgb" else (len(items), 256, 256)
        arr = np.lib.format.open_memmap(f, "w+", np.uint8, shape)
        jobs = [(str(mc.abspath(p)), method, str(mc.abspath(npz))) for p, _, _ in items]
        for k, x in enumerate(mc.pmap(_prep_job, jobs, workers, f"{ds}/{method}", 8)):
            arr[k] = x
        arr.flush()
        del arr
    return np.load(f, mmap_mode="r")


def build(name, n_cls):
    import torch.nn as nn
    from torchvision import models
    if name == "mnv3l":
        m = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.IMAGENET1K_V1)
        m.classifier[3] = nn.Linear(m.classifier[3].in_features, n_cls)
    else:
        m = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
        m.fc = nn.Linear(m.fc.in_features, n_cls)
    return m


def batch(X, idx, train, g, dev):
    import torch
    import torch.nn.functional as F
    x = torch.from_numpy(np.stack([X[i] for i in idx])).to(dev).float() / 255.0
    x = x.permute(0, 3, 1, 2) if x.dim() == 4 else x[:, None].repeat(1, 3, 1, 1)
    if train:
        out = []
        for k in range(len(x)):
            for _ in range(10):
                area = 256 * 256 * (0.6 + 0.4 * torch.rand(1, generator=g).item())
                r = float(np.exp(np.log(3 / 4) + (np.log(4 / 3) - np.log(3 / 4)) * torch.rand(1, generator=g).item()))
                cw, ch = int(round(np.sqrt(area * r))), int(round(np.sqrt(area / r)))
                if cw <= 256 and ch <= 256:
                    break
            else:
                cw = ch = 256
            y0 = int(torch.randint(0, 256 - ch + 1, (1,), generator=g))
            x0 = int(torch.randint(0, 256 - cw + 1, (1,), generator=g))
            c = F.interpolate(x[k:k + 1, :, y0:y0 + ch, x0:x0 + cw], size=(224, 224), mode="bilinear",
                              align_corners=False, antialias=True)
            if torch.rand(1, generator=g).item() < 0.5:
                c = torch.flip(c, (3,))
            out.append(c)
        x = torch.cat(out)
    else:
        x = x[:, :, 16:240, 16:240]
    m = torch.tensor([0.485, 0.456, 0.406], device=dev).view(1, 3, 1, 1)
    s = torch.tensor([0.229, 0.224, 0.225], device=dev).view(1, 3, 1, 1)
    return (x - m) / s


def run_one(ds, method, clf, seed, items, X, epochs=15, bs=16, lr=5e-4):
    import copy
    import torch
    torch.manual_seed(seed)
    torch.backends.cudnn.benchmark = False
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    y = np.array([lab for _, lab, _ in items])
    part = np.array([s for _, _, s in items])
    tr, va, te = (np.where(part == p)[0] for p in ("train", "val", "test"))
    model = build(clf, int(y.max()) + 1).to(dev)
    opt = torch.optim.Adam(model.parameters(), lr)
    crit = torch.nn.CrossEntropyLoss()
    g = torch.Generator().manual_seed(seed)
    yt = torch.from_numpy(y).to(dev)

    def accuracy(idx):
        model.eval()
        pred = []
        with torch.no_grad():
            for a in range(0, len(idx), 64):
                pred.append(model(batch(X, idx[a:a + 64], False, g, dev)).argmax(1))
        p = torch.cat(pred)
        return float((p == yt[torch.from_numpy(idx).to(dev)]).float().mean()), p.cpu().numpy()

    best, best_state, best_ep, t0 = -1.0, None, 0, time.perf_counter()
    for ep in range(epochs):
        model.train()
        perm = tr[torch.randperm(len(tr), generator=g).numpy()]
        for a in range(0, len(perm), bs):
            b = perm[a:a + bs]
            loss = crit(model(batch(X, b, True, g, dev)), yt[torch.from_numpy(b).to(dev)])
            opt.zero_grad()
            loss.backward()
            opt.step()
        acc, _ = accuracy(va)
        if acc > best:
            best, best_ep, best_state = acc, ep + 1, copy.deepcopy(model.state_dict())
        print(f"      epoch {ep + 1:2d}/{epochs}  val {acc:.4f}  (best {best:.4f} @ {best_ep})", flush=True)
    model.load_state_dict(best_state)
    test_acc, pred = accuracy(te)
    return {"dataset": ds, "method": method, "classifier": clf, "seed": seed, "best_epoch": best_ep,
            "val_acc": best, "test_acc": test_acc, "n_train": len(tr), "n_val": len(va), "n_test": len(te),
            "train_s": round(time.perf_counter() - t0, 1), "test_correct": (pred == y[te]).astype(int).tolist(),
            "test_images": [items[i][0] for i in te]}


def mcnemar_p(a, b):
    from scipy.stats import binomtest
    a, b = np.asarray(a), np.asarray(b)
    n01, n10 = int(np.sum((a == 0) & (b == 1))), int(np.sum((a == 1) & (b == 0)))
    return float(binomtest(n01, n01 + n10, 0.5).pvalue) if n01 + n10 else 1.0


def picture_p(a_runs, b_runs):
    """Wilcoxon signed-rank p over pictures: share of seeds correct, method a against method b (same seeds)."""
    d = {}
    for s in sorted(set(a_runs) & set(b_runs)):
        x, y = (dict(zip(q[s]["test_images"], q[s]["test_correct"])) for q in (a_runs, b_runs))
        for i in x:
            d.setdefault(i, []).append(x[i] - y[i])
    return stt.wilcoxon_p([float(np.mean(v)) for v in d.values()]), len(d)


def summarise(runs, out):
    table, fam, famp = [], [], []
    for ds in DATASETS:
        for clf in CLASSIFIERS:
            R = {m: {r["seed"]: r for r in runs if r["dataset"] == ds and r["classifier"] == clf and r["method"] == m}
                 for m in METHODS}
            if not R["proposed"]:
                continue
            row = {"dataset": ds, "classifier": CLASSIFIERS[clf]}
            for m, lab in METHODS.items():
                acc = [R[m][s]["test_acc"] * 100 for s in sorted(R[m])]
                row[f"{m}_mean"], row[f"{m}_sd"] = (float(np.mean(acc)), float(np.std(acc, ddof=1)) if len(acc) > 1 else float("nan")) if acc else (float("nan"), float("nan"))
                row["seeds"] = len(acc) if m == "proposed" else row.get("seeds")
            for other in COMPARE:
                common = sorted(set(R["proposed"]) & set(R[other]))
                if common:
                    c = stt.seed_compare([R["proposed"][s]["test_acc"] * 100 for s in common],
                                         [R[other][s]["test_acc"] * 100 for s in common])
                    row[f"delta_vs_{other}"], row[f"p_vs_{other}"] = c["mean_diff"], c["p"]
                    a = sum((R["proposed"][s]["test_correct"] for s in common), [])
                    b = sum((R[other][s]["test_correct"] for s in common), [])
                    row[f"mcnemar_p_vs_{other}"] = mcnemar_p(a, b)
                    row[f"picture_p_vs_{other}"], row["test_pictures"] = picture_p(R["proposed"], R[other])
                    famp.append((len(table), other, row[f"picture_p_vs_{other}"]))
                    fam.append((len(table), other, c["p"]))
            table.append(row)
    for (k, other, _), p in zip(fam, stt.holm([f[2] for f in fam])):
        table[k][f"p_holm_vs_{other}"] = float(p)
    for (k, other, _), p in zip(famp, stt.holm([f[2] for f in famp])):
        table[k][f"picture_p_holm_vs_{other}"] = float(p)
    mc.write_rows(out / "table.csv", table, list(dict.fromkeys(k for r in table for k in r)))
    f2 = lambda v: "" if v is None or not np.isfinite(v) else f"{v:.2f}"
    L = ["# Downstream recognition", "",
         f"_downstream.py, {time.strftime('%d %b %Y %H:%M')}. Test accuracy (%) at the best-validation epoch, mean ± sd "
         f"over seeds; delta = Proposed - other (percentage points); p = paired t over seeds, Holm over this table; "
         f"p per picture = Wilcoxon on each test picture's share of seeds classified correctly, Holm over this table._", "",
         "| Dataset | Classifier | RGB (colour ref.) | BT.709 | cv2decolor | Lu RT | Proposed | "
         + " | ".join(f"delta vs {METHODS[o]} | p over seeds (Holm) | p per picture (Holm)" for o in COMPARE) + " | Seeds |",
         "|" + "---|" * (8 + 3 * len(COMPARE))]
    nan = float("nan")
    for r in table:
        L.append(f"| {r['dataset']} | {r['classifier']} | " + " | ".join(
            f"{f2(r[m + '_mean'])} ± {f2(r[m + '_sd'])}" for m in ("rgb", "bt709", "cv2decolor", "lu_rt", "proposed")) + " | "
            + " | ".join(f"{r.get('delta_vs_' + o, nan):+.2f} | {stt.fmt_p(r.get('p_holm_vs_' + o, nan))} | "
                         f"{stt.fmt_p(r.get('picture_p_holm_vs_' + o, nan))}" for o in COMPARE) + f" | {r['seeds']} |")
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=list(DATASETS))
    ap.add_argument("--methods", nargs="+", default=list(METHODS))
    ap.add_argument("--classifiers", nargs="+", default=list(CLASSIFIERS))
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    man = json.loads((paths.FROZEN / "manifest.json").read_text(encoding="utf-8")) if (paths.FROZEN / "manifest.json").exists() else None
    if man is None and "proposed" in a.methods:
        raise SystemExit("no frozen model -- run freeze.py first")
    npz = str(paths.FROZEN / "final_np.npz")
    out = paths.results_dir("DOWNSTREAM")
    runs = []
    for ds in a.datasets:
        for seed in a.seeds:
            items = sorted(split_items(ds, seed))      # same image order (and cache) for every seed
            for m in a.methods:
                X = None
                for clf in a.classifiers:
                    f = out / "runs" / f"{ds}_{m}_{clf}_s{seed}_{mc.list_key([p for p, _, _ in items])}.json"
                    if f.exists():
                        runs.append(json.loads(f.read_text(encoding="utf-8")))
                        continue
                    if X is None:
                        X = np.asarray(cached(ds, m, items, npz, PLAN.workers))
                    print(f"  {ds} / {METHODS[m]} / {CLASSIFIERS[clf]} / seed {seed}", flush=True)
                    r = run_one(ds, m, clf, seed, items, X, a.epochs)
                    r["frozen_sha"] = man["deployed_sha"] if man else None
                    mc.write_json(f, r)
                    runs.append(r)
                    print(f"    test {r['test_acc']:.4f} (val {r['val_acc']:.4f} @ epoch {r['best_epoch']}), {r['train_s']} s")
    summarise(runs, out)


if __name__ == "__main__":
    main()
