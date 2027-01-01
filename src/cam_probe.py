"""
cam_probe.py  --  what does the webcam deliver with NO processing?
====================================================================================
A live demo can only be as fast as its camera. Many webcams lower their own frame rate when
the scene is dim (auto-exposure keeps the shutter open longer than 1/30 s).
This script opens the camera exactly as live_demo.py does (same back-end order, same size),
reads frames as fast as the camera hands them over, does nothing else, and reports:

  * the rate the driver CLAIMS (CAP_PROP_FPS) and the rate it DELIVERS (median gap, p95 gap)
  * the mean brightness of the frames (0-255), so a low rate can be tied to a dark scene
  * the exposure settings the driver reports (driver-dependent; may read 0 or -1)

Run it twice -- once in the room as it is, once with a lamp on the scene -- and compare.
If the rate rises with light, the camera (not the laptop) limited the live demo.

    python src/cam_probe.py                            # usb:0, 640 px wide, 10 s
    python src/cam_probe.py --cam usb:1 --seconds 20
    python src/cam_probe.py --exposure -6              # try a fixed exposure (DirectShow: 2^-6 s)

Writes results/live/<device>_<time>_camprobe.csv (one row per frame) and prints a summary.
Nothing else is changed; the camera is released at the end.
"""
import argparse, csv, time

from live_demo import USBCameraThread, _INFO     # first: applies the device policy (threads,
                                                 # priority) before numpy and OpenCV load
import cv2
import numpy as np

import paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cam", default="usb:0", help="usb:N (webcams only)")
    ap.add_argument("--width", type=int, default=640, help="requested width, px (4:3 height)")
    ap.add_argument("--seconds", type=float, default=10.0)
    ap.add_argument("--backend", type=int, default=None,
                    help="force an OpenCV capture backend (e.g. 700 = CAP_DSHOW)")
    ap.add_argument("--exposure", type=float, default=None,
                    help="turn auto-exposure off and set this value (driver-dependent units)")
    a = ap.parse_args()

    kind, _, num = a.cam.partition(":")
    if kind != "usb":
        raise SystemExit("cam_probe.py is for USB webcams (usb:N)")
    cam = USBCameraThread(int(num or 0), (a.width, int(a.width * 3 / 4)), a.backend)  # not started
    cap = cam.cap
    if a.exposure is not None:
        for v in (0.25, 1, 0):                       # 'manual' differs between V4L2/DSHOW/MSMF
            cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, v)
        cap.set(cv2.CAP_PROP_EXPOSURE, a.exposure)
    claimed = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    auto_exp, exp = cap.get(cv2.CAP_PROP_AUTO_EXPOSURE), cap.get(cv2.CAP_PROP_EXPOSURE)
    print(f"camera : {a.cam}, back-end {cam.backend}, {w}x{h}, driver claims {claimed:.2f} fps")
    print(f"exposure (as the driver reports it): auto={auto_exp:g}  value={exp:g}")
    print(f"reading for {a.seconds:.0f} s with no processing ...")

    for _ in range(10):                              # let auto-exposure settle a little
        cap.read()
    rows, t0 = [], time.perf_counter()
    while True:
        ok, f = cap.read()
        t = time.perf_counter() - t0
        if ok:
            small = cv2.resize(f, (64, 48), interpolation=cv2.INTER_AREA)
            rows.append((len(rows) + 1, t, float(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).mean())))
        if t >= a.seconds:
            break
    cap.release()

    if len(rows) < 3:
        raise SystemExit("fewer than 3 frames arrived -- is another program using the camera?")
    ts = np.array([r[1] for r in rows])
    gaps = np.diff(ts) * 1e3
    bright = np.array([r[2] for r in rows])
    rate = (len(ts) - 1) / (ts[-1] - ts[0])
    out = paths.results_dir("live") / f"{_INFO.label()}_{time.strftime('%Y%m%d-%H%M%S')}_camprobe.csv"
    with open(out, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["frame", "t_s", "mean_brightness"])
        wr.writerows((n, f"{t:.4f}", f"{b:.1f}") for n, t, b in rows)

    print("-" * 70)
    print(f"delivered : {len(ts)} frames in {ts[-1] - ts[0]:.1f} s = {rate:.1f} frames/s "
          f"(driver claimed {claimed:.1f})")
    print(f"frame gap : median {np.median(gaps):.1f} ms   p95 {np.percentile(gaps, 95):.1f} ms   "
          f"max {gaps.max():.1f} ms")
    print(f"brightness: mean {bright.mean():.0f} of 255 (min {bright.min():.0f}, max {bright.max():.0f})")
    if claimed and rate < 0.8 * claimed:
        print(f"-> the camera delivered {rate / claimed:.0%} of its claimed rate with nothing else "
              f"running. A live demo on this camera cannot exceed ~{rate:.0f} fps here; "
              f"more light (or a fixed --exposure) usually raises it.")
    else:
        print("-> the camera delivers its claimed rate; a slower live demo is the device's limit.")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
