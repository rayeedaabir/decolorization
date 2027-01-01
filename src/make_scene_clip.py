"""make_scene_clip.py -- a test clip WITH scene changes, for D19.

The demo clip shows one scene, so it cannot tell whether a smoothing rule still follows a cut.
This clip is built from development images only (DIV2K training images; no test image): 16 scenes of
2 s at 30 frames/s, each a slow pan and zoom over one picture, with a hard cut between scenes and a
0.5 s cross-fade at every fourth change. A camera's imperfections are added so that flicker can
happen: exposure drifting by +-8 % and Gaussian noise (sd 2 of 255). Everything comes from a fixed
seed. It is a synthetic clip: say so wherever its numbers are used.

    python src/make_scene_clip.py        # -> data/clips/scene_clip_640.mp4 and .json (cuts, sources)

A clip you recorded yourself is prepared by the same script (resized to 640 px, changes written beside it):

    python src/make_scene_clip.py --recorded C:\\path\\clip.mp4                      # lists the changes it finds
    python src/make_scene_clip.py --recorded C:\\path\\clip.mp4 --changes 10.2-10.9,21.5,33-33.6
                                     # -> data/clips/recorded_clip_640.mp4 and .json; D19S then uses it
    python src/make_scene_clip.py --recorded C:\\path\\clip.mp4 --changes auto      # takes every change it finds

--changes: seconds in the clip; "a-b" when the change takes time (turning the camera), one number for a cut.
"""
import argparse
import json

import cv2
import numpy as np

import m2common as mc
import paths


def scenes(pool_paths, n, seed):
    div = [p for p in pool_paths if mc.source_of(p) == "DIV2K"]
    rng = np.random.default_rng(seed)
    return [div[i] for i in rng.choice(len(div), min(n, len(div)), replace=False)]


def render(img, t, move, W, H):
    """One view of the picture: a window of the clip's shape that moves and zooms with t in [0, 1]."""
    h, w = img.shape[:2]
    z0, z1, a, b = move
    base = min(w / W, h / H)
    s = base * (z0 + (z1 - z0) * t)                        # source pixels per clip pixel
    cx = W * s / 2 + (w - W * s) * (a[0] + (b[0] - a[0]) * t)
    cy = H * s / 2 + (h - H * s) * (a[1] + (b[1] - a[1]) * t)
    M = np.array([[s, 0, cx - W * s / 2], [0, s, cy - H * s / 2]], np.float64)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)


def make(dst, n=16, frames=60, fade=15, size=(640, 360), fps=30.0, seed=19):
    W, H = size
    src = scenes(mc.read_list(paths.SPLITS / "dev_pool.txt"), n, seed)
    rng = np.random.default_rng(seed + 1)
    moves = [(rng.uniform(0.7, 0.95), rng.uniform(0.7, 0.95), rng.random(2), rng.random(2)) for _ in src]
    dst.parent.mkdir(parents=True, exist_ok=True)
    vw = cv2.VideoWriter(str(dst), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    if not vw.isOpened():
        raise SystemExit(f"could not open {dst} for writing")
    def load(p):
        x = cv2.imdecode(np.fromfile(str(mc.abspath(p)), np.uint8), cv2.IMREAD_COLOR)
        f = max(1.0, min(x.shape[1] / W, x.shape[0] / H))  # shrink once: views are then sampled about 1:1
        return cv2.resize(x, None, fx=1 / f, fy=1 / f, interpolation=cv2.INTER_AREA) if f > 1 else x
    cuts, k, prev = [], 0, None
    for s, p in enumerate(src):
        img = load(p)
        kind = None if s == 0 else ("fade" if s % 4 == 0 else "cut")
        if kind:
            cuts.append({"frame": k, "kind": kind, "settled_from": k + (fade if kind == "fade" else 0)})
        for i in range(frames):
            f = render(img, i / max(1, frames - 1), moves[s], W, H)
            if kind == "fade" and i < fade:
                f = cv2.addWeighted(prev, 1 - (i + 1) / (fade + 1), f, (i + 1) / (fade + 1), 0)
            last = f
            gain = 1 + 0.08 * np.sin(2 * np.pi * k / 150)
            noise = rng.normal(0, 2, f.shape).astype(np.float32)
            vw.write(np.clip(f * np.float32(gain) + noise + 0.5, 0, 255).astype(np.uint8))
            k += 1
        prev = last
    vw.release()
    mc.write_json(dst.with_suffix(".json"), {"frames": k, "fps": fps, "scenes": src, "frames_per_scene": frames, "fade": fade,
                                            "changes": cuts, "seed": seed, "noise_sd_of_255": 2, "exposure_drift": 0.08})
    return k


def find_changes(src, width=64):
    """Times (s) where the picture changes much faster than usual for this clip -> [(start, end)]. A suggestion only."""
    cap = cv2.VideoCapture(str(src))
    fps, prev, d = cap.get(cv2.CAP_PROP_FPS) or 30.0, None, []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        x = cv2.resize(f, (width, 36), interpolation=cv2.INTER_AREA).astype(np.float32)
        d.append(0.0 if prev is None else float(np.abs(x - prev).mean()))
        prev = x
    d = np.array(d)
    if not len(d):
        raise SystemExit(f"no frames in {src}")
    lim = max(6.0, float(np.median(d) + 8 * np.median(np.abs(d - np.median(d)))))
    out = []
    for k in np.flatnonzero(d > lim):
        if out and k - out[-1][1] <= fps * 0.7:
            out[-1][1] = int(k)
        else:
            out.append([int(k), int(k)])
    return [(max(0, a - 1) / fps, b / fps) for a, b in out], fps, len(d)


def recorded(src, dst, changes, width=640):
    """Resize a recorded clip and write its scene changes beside it."""
    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W, H = width, int(round(width * cap.get(cv2.CAP_PROP_FRAME_HEIGHT) / cap.get(cv2.CAP_PROP_FRAME_WIDTH) / 2)) * 2
    dst.parent.mkdir(parents=True, exist_ok=True)
    vw, n = cv2.VideoWriter(str(dst), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H)), 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        vw.write(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA))
        n += 1
    vw.release()
    ch = [{"frame": int(round(a * fps)), "kind": "cut" if b == a else "turn", "settled_from": int(round(b * fps))} for a, b in changes]
    if any(c["settled_from"] >= n for c in ch) or any(y["frame"] <= x["settled_from"] for x, y in zip(ch, ch[1:])):
        raise SystemExit("--changes must be in order, not overlap, and lie inside the clip")
    mc.write_json(dst.with_suffix(".json"), {"frames": n, "fps": fps, "recorded": True, "changes": ch})
    return n


def parse_changes(t):
    out = []
    for p in t.split(","):
        a, _, b = p.strip().partition("-")
        out.append((float(a), float(b or a)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--recorded", default=None, help="a clip you recorded")
    ap.add_argument("--changes", default=None, help='seconds, e.g. "10.2-10.9,21.5"; or auto = all that the script finds')
    ap.add_argument("--out", default="data/clips/scene_clip_640.mp4")
    a = ap.parse_args()
    if a.recorded:
        if a.changes is None:
            found, fps, n = find_changes(a.recorded)
            print(f"{n} frames at {fps:.2f} frames/s. Changes found (check them against the clip, correct them, then run again with):")
            print("  --changes " + ",".join(f"{x:.1f}-{y:.1f}" for x, y in found) if found else "  none found: give --changes yourself")
        else:
            if a.changes == "auto":                     # every change found, none picked by hand
                found = find_changes(a.recorded)[0]
                a.changes = ",".join(f"{x:.3f}-{y:.3f}" for x, y in found)
                print(f"{len(found)} changes, all found by the script: {a.changes}")
            n = recorded(a.recorded, mc.abspath("data/clips/recorded_clip_640.mp4"), parse_changes(a.changes))
            print(f"wrote data/clips/recorded_clip_640.mp4 ({n} frames) and its .json. Now: run_all.ps1 -Phase C -Only D19S,tables")
        raise SystemExit(0)
    n = make(mc.abspath(a.out))
    print(f"wrote {a.out}: {n} frames, with its scene changes in the .json beside it")
