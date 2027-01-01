#!/usr/bin/env python3
"""prep_clip.py -- make the standard demo clip once, then use it on every device.

Resizes a recorded clip to a fixed width (aspect ratio kept), keeps its frame rate, and
writes an mp4. A 1080p phone/camera clip costs every device a 1080p decode per frame, which
on a Raspberry Pi 5 (no H.264 hardware decoder) competes with the pipeline itself; at the
capture width the demo uses anyway (640 px) the decode is cheap and the file is small.

    python src/prep_clip.py data/clips/demo_clip-2.mp4 data/clips/demo_clip_640.mp4
    python src/prep_clip.py in.mp4 out.mp4 --width 640 --seconds 20
"""
import argparse
import os
import sys

import cv2


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--width", type=int, default=640)
    ap.add_argument("--seconds", type=float, default=0, help="keep only the first N seconds (0 = all)")
    a = ap.parse_args()

    cap = cv2.VideoCapture(a.src)
    if not cap.isOpened():
        sys.exit(f"could not open {a.src}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    w0, h0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    w = a.width - a.width % 2
    h = int(round(w * h0 / w0))
    h -= h % 2
    limit = int(round(a.seconds * fps)) if a.seconds else 0
    os.makedirs(os.path.dirname(os.path.abspath(a.dst)), exist_ok=True)
    out = cv2.VideoWriter(a.dst, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    if not out.isOpened():
        sys.exit(f"could not open {a.dst} for writing")
    n = 0
    while True:
        ok, f = cap.read()
        if not ok or (limit and n >= limit):
            break
        out.write(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA))
        n += 1
    cap.release()
    out.release()

    chk = cv2.VideoCapture(a.dst)
    n_out = int(chk.get(cv2.CAP_PROP_FRAME_COUNT))
    fps_out = chk.get(cv2.CAP_PROP_FPS)
    chk.release()
    mb = os.path.getsize(a.dst) / 1e6
    print(f"{a.src}: {w0}x{h0} @ {fps:.2f} fps  ->  {a.dst}: {w}x{h} @ {fps_out:.2f} fps, "
          f"{n} frames ({n / fps:.1f} s), {mb:.1f} MB")
    if n_out and abs(n_out - n) > 1:
        print(f"warning: the written file reports {n_out} frames, not {n}")


if __name__ == "__main__":
    main()
