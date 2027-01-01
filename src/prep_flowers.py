"""Oxford Flowers-102 as a folder per class, for the recognition test (downstream.py).

    python src/prep_flowers.py --out data/Flowers102

Needs torchvision; about 350 MB download, once.
"""
import argparse, os, shutil
from collections import defaultdict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/Flowers102")
    ap.add_argument("--root", default="data/_flowers_raw", help="download cache")
    ap.add_argument("--per-class", type=int, default=0,
                    help="cap images per class (0 = all; 40 keeps runtime near UCM's)")
    a = ap.parse_args()

    from torchvision.datasets import Flowers102

    os.makedirs(a.root, exist_ok=True)
    parts = [Flowers102(root=a.root, split=s, download=True)
             for s in ("train", "val", "test")]
    print(f"downloaded Flowers102: {sum(len(p) for p in parts)} images total")

    by_class = defaultdict(list)
    for p in parts:
        for path, label in zip(p._image_files, p._labels):
            by_class[int(label)].append(path)

    n = 0
    for label, paths in sorted(by_class.items()):
        d = os.path.join(a.out, f"class_{label:03d}")
        os.makedirs(d, exist_ok=True)
        sel = sorted(paths)[:a.per_class] if a.per_class else sorted(paths)
        for src in sel:
            dst = os.path.join(d, os.path.basename(str(src)))
            if not os.path.exists(dst):
                shutil.copy2(str(src), dst)
            n += 1
    print(f"wrote {n} images across {len(by_class)} classes -> {a.out}")


if __name__ == "__main__":
    main()
