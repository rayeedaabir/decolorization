"""trim_demo.py -- cut a demo video and its timing log together.

A recording of live_demo.py runs at a constant rate, and its log (<run>_fps_log.csv) says when each processed
frame was captured. Second s of the video is second s after the first captured frame, so one list of times
cuts both. Rows of the log are copied unchanged; four columns are added at the end:

    segment            1, 2, ... in the order of --keep
    source_video_s     place of the frame in the original video
    video_s            place of the frame in the trimmed video
    on_screen_before   1 for the frame that was already on the screen when the part begins

Sound is never written (OpenCV drops it), so this also mutes the phone videos.

    python src/trim_demo.py --video results/live/pc_20261228-045047_cam.mp4 --sheet
        writes ..._sheet.jpg: one small picture every 5 s with its time. Use it to choose the parts.
    python src/trim_demo.py --video results/live/pc_20261228-045047_cam.mp4 --check-flash
        lists the parts with more than three flashes in one second. They may not be published: cut them out.
    python src/trim_demo.py --video results/live/pc_20261228-045047_cam.mp4 --keep 12-45,1:10-1:35
        writes ..._trim.mp4 and ..._trim_fps_log.csv, and checks the trimmed video for flashes.

--crop x,y,w,h   keep only this part of the picture, as shares of its width and height (0.1,0,0.8,1 cuts 10 % off
                 the left and the right side)
--width N        scale the result to N pixels wide (1280 is enough for a supplement)
--out-dir DIR    where to write (default: beside the video). The original video and log are never changed.

Flash check: after WCAG 2 (success criterion 2.3.1), a flash is a pair of opposite changes of the relative
luminance of 0.1 or more, with the darker side below 0.8. The rule allows larger flashes when they are small;
this check is stricter and reports them from 10 % of the picture on. It looks at the video, not at a screen
measurement, so watch the result once yourself.
"""
import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np


def seconds(t):
    s = 0.0
    for part in t.strip().split(":"):
        s = 60 * s + float(part)
    return s


def parse_keep(text):
    out = []
    for part in text.split(","):
        a, b = part.split("-")
        a, b = seconds(a), seconds(b)
        if b <= a:
            sys.exit(f"--keep: {part.strip()} ends before it begins")
        out.append((a, b))
    if any(out[i + 1][0] < out[i][1] for i in range(len(out) - 1)):
        sys.exit("--keep: the parts must be in order and must not overlap")
    return out


def clock(s):
    s = round(s, 1)
    return f"{int(s // 60)}:{s % 60:04.1f}"


def open_video(path):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        sys.exit(f"cannot open {path}")
    return cap, cap.get(cv2.CAP_PROP_FPS) or 30.0, int(cap.get(cv2.CAP_PROP_FRAME_COUNT))


def find_log(video):
    p = video.with_name(video.stem + "_fps_log.csv")
    return p if p.exists() else None


def ticks(rows, fps, every):
    """The video frame on which each row of the log was drawn (the rule of live_demo.py's Recorder)."""
    if every:                                                              # a clip shown frame by frame: one row, one frame
        return list(range(len(rows)))
    t0 = float(rows[0]["capture_s"])
    return [int(round((float(r["capture_s"]) - t0) * fps)) for r in rows]


_GRID = (64, 36)
_LIN = np.where(np.arange(256) / 255.0 <= 0.04045, np.arange(256) / 255.0 / 12.92, ((np.arange(256) / 255.0 + 0.055) / 1.055) ** 2.4).astype(np.float32)


def luminance(frame):
    small = cv2.resize(frame, _GRID, interpolation=cv2.INTER_AREA)
    return _LIN[small] @ np.array([0.0722, 0.7152, 0.2126], np.float32)    # OpenCV order: B, G, R


class FlashCheck:
    """Counts opposite luminance changes per cell of a 64 x 36 grid in the last second."""
    def __init__(self, fps, area=0.10):
        self.fps, self.area, self.n = fps, area, 0
        self.lo = self.hi = self.dir = None
        self.hist, self.bad = [], []

    def add(self, frame):
        y = luminance(frame)
        if self.lo is None:
            self.lo, self.hi, self.dir = y.copy(), y.copy(), np.zeros(y.shape, np.int8)
        self.lo, self.hi = np.minimum(self.lo, y), np.maximum(self.hi, y)
        up = (y - self.lo >= 0.1) & (self.lo < 0.8) & (self.dir <= 0)
        down = (self.hi - y >= 0.1) & (y < 0.8) & (self.dir >= 0) & ~up
        turn = up | down
        self.dir[up], self.dir[down] = 1, -1
        self.lo[turn] = y[turn]
        self.hi[turn] = y[turn]
        self.lo = np.where(self.dir < 0, y.clip(max=self.lo), self.lo)
        self.hi = np.where(self.dir > 0, y.clip(min=self.hi), self.hi)
        self.hist.append(turn)
        if len(self.hist) > int(round(self.fps)):
            self.hist.pop(0)
        share = float((np.sum(self.hist, 0) >= 7).mean())                  # 7 changes = more than three flashes
        self.bad.append(share >= self.area)
        self.n += 1

    def ranges(self):
        """[(first second, last second)] of the parts that break the rule, each with the second before it."""
        out = []
        for i, b in enumerate(self.bad):
            if not b:
                continue
            a, e = max(0.0, i / self.fps - 1.0), (i + 1) / self.fps
            if out and a <= out[-1][1] + 1.0:
                out[-1][1] = e
            else:
                out.append([a, e])
        return out


def report(rs, what):
    if not rs:
        print(f"flash check of {what}: no part with more than three flashes in one second")
    else:
        print(f"flash check of {what}: MORE THAN THREE FLASHES in one second at "
              + ", ".join(f"{clock(a)}-{clock(b)}" for a, b in rs) + "   -> leave these parts out of --keep")
    return rs


def sheet(video, step, out):
    cap, fps, n = open_video(video)
    tiles, i = [], 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if i % max(1, int(round(step * fps))) == 0:
            ok, f = cap.retrieve()
            h = int(round(240 * f.shape[0] / f.shape[1]))
            t = cv2.resize(f, (240, h), interpolation=cv2.INTER_AREA)
            cv2.rectangle(t, (0, 0), (74, 18), (0, 0, 0), -1)
            cv2.putText(t, clock(i / fps), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
            tiles.append(t)
        i += 1
    cols = 8
    tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % cols)
    img = np.vstack([np.hstack(tiles[k:k + cols]) for k in range(0, len(tiles), cols)])
    cv2.imwrite(str(out), img)
    print(f"wrote {out}   (one picture every {step:g} s, {n} frames at {fps:.2f} frames/s)")


def main():
    ap = argparse.ArgumentParser(description="trim a demo video and its log together")
    ap.add_argument("--video", required=True)
    ap.add_argument("--log", default="auto", help="the run's _fps_log.csv (found by itself), or none")
    ap.add_argument("--keep", default="", help="parts to keep, in seconds or m:ss, e.g. 12-45,1:10-1:35")
    ap.add_argument("--sheet", action="store_true", help="overview picture with times")
    ap.add_argument("--sheet-every", type=float, default=5.0)
    ap.add_argument("--check-flash", action="store_true", help="list the parts with more than three flashes per second")
    ap.add_argument("--crop", default="", help="x,y,w,h as shares of the picture")
    ap.add_argument("--width", type=int, default=0)
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--name", default="", help="name of the result without ending (default: <video>_trim)")
    a = ap.parse_args()
    video = Path(a.video)
    out_dir = Path(a.out_dir) if a.out_dir else video.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    if a.sheet:
        sheet(video, a.sheet_every, out_dir / f"{video.stem}_sheet.jpg")
    if a.check_flash:
        cap, fps, _ = open_video(video)
        fc = FlashCheck(fps)
        while True:
            ok, f = cap.read()
            if not ok:
                break
            fc.add(f)
        report(fc.ranges(), video.name)
    if not a.keep:
        if not (a.sheet or a.check_flash):
            sys.exit("give --keep, --sheet or --check-flash")
        return

    keep = parse_keep(a.keep)
    cap, fps, n = open_video(video)
    name = a.name or f"{video.stem}_trim"
    out = out_dir / f"{name}.mp4"
    if out.resolve() == video.resolve():
        sys.exit("the result would replace the original video: choose another --name")
    if keep[-1][0] * fps >= n:
        sys.exit(f"the video is only {n / fps:.1f} s long")
    seg = [(int(round(s * fps)), min(n, int(round(e * fps)))) for s, e in keep]
    start = np.concatenate([[0], np.cumsum([e - s for s, e in seg])])        # first output frame of each part
    w, i, cur, wrote, fc = None, 0, 0, 0, FlashCheck(fps)
    while cur < len(seg):
        if i < seg[cur][0]:
            if not cap.grab():
                break
            i += 1
            continue
        ok, f = cap.read()
        if not ok:
            break
        if a.crop:
            x, y, cw, ch = (float(v) for v in a.crop.split(","))
            H, W = f.shape[:2]
            f = f[int(y * H):int((y + ch) * H), int(x * W):int((x + cw) * W)]
        if a.width and a.width != f.shape[1]:
            f = cv2.resize(f, (a.width, int(round(a.width * f.shape[0] / f.shape[1]))), interpolation=cv2.INTER_AREA)
        f = f[:f.shape[0] // 2 * 2, :f.shape[1] // 2 * 2]                    # H.264 needs even sides
        if w is None:
            w = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), fps, (f.shape[1], f.shape[0]))
            if not w.isOpened():
                sys.exit(f"cannot write {out}")
        w.write(f)
        fc.add(f)
        wrote += 1
        i += 1
        if i >= seg[cur][1]:
            cur += 1
    if w is None:
        sys.exit("nothing written: check --keep")
    w.release()
    print(f"wrote {out}   {wrote} frames, {wrote / fps:.1f} s, no sound")
    ff = shutil.which("ffmpeg")
    if ff:                                                                   # H.264 plays everywhere, also in a browser
        tmp = out.with_name(out.stem + "_h264.mp4")
        r = subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(out), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", str(tmp)])
        if r.returncode == 0:
            print(f"wrote {tmp}   the same video as H.264 (smaller, plays in every browser): use this one")
    report(fc.ranges(), out.name)

    log = None if a.log == "none" else (find_log(video) if a.log == "auto" else Path(a.log))
    if log is None:
        print("no log beside this video: only the video was cut")
        return
    with open(log, newline="", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        cols, rows = rd.fieldnames, list(rd)
    every = "_clip_" in f"{video.stem}_" and "_clip-rt" not in video.stem
    tk = ticks(rows, fps, every)
    res = []
    for k, (s, e) in enumerate(seg):
        idx = [j for j, t in enumerate(tk) if s <= t < e]
        before = [j for j, t in enumerate(tk) if t < s]
        if before and (not idx or tk[idx[0]] > s):
            idx = [before[-1]] + idx                                         # still on the screen when the part begins
        for j in idx:
            old = tk[j] < s
            res.append([rows[j][c] for c in cols] + [k + 1, f"{tk[j] / fps:.3f}", f"{(start[k] + max(0, tk[j] - s)) / fps:.3f}", int(old)])
        new = sum(1 for j in idx if tk[j] >= s)
        print(f"part {k + 1}: {clock(s / fps)}-{clock(e / fps)} of the original, {e - s} video frames, {new} processed frames = {new / ((e - s) / fps):.1f} per second")
    lo = out_dir / f"{name}_fps_log.csv"
    with open(lo, "w", newline="", encoding="utf-8") as fh:
        cw = csv.writer(fh)
        cw.writerow(cols + ["segment", "source_video_s", "video_s", "on_screen_before"])
        cw.writerows(res)
    print(f"wrote {lo}   {len(res)} of {len(rows)} rows")


if __name__ == "__main__":
    main()
