#!/usr/bin/env python3
"""pi_power_bench.py -- sustained latency / power / thermal / memory bench.

Power readings: the raw output of `vcgencmd pmic_read_adc` is saved beside the results (*_pmic.txt). On a
Raspberry Pi the script stops at the start when it finds no readings (--no-power measures anyway);
--test-power prints one reading and ends. The run reported in the article has no power values: on that day
the script could not read them.

Runs on the Raspberry Pi 5 (power from the PMIC via `vcgencmd pmic_read_adc`, no external
meter) and also on a PC or laptop (latency, memory and temperature only; power reads n/a).

How it measures:
  * the per-stage split uses the deployed path (pipeline.py);
  * telemetry is sampled on its own thread, outside the timed loop;
  * an idle baseline is measured first, so energy per frame is reported both as total and
    ABOVE IDLE (the part the method actually costs). Relative energy between methods,
    measured the same way on the same board, is the robust headline;
  * real images (--images) instead of random noise (noise is unfair to content-dependent
    rivals such as cv2decolor); every method gets the same uint8 frames;
  * one compute thread by default (--threads 0 = library defaults), same as bench_pipeline;
  * a cool-down between methods with the start temperature recorded, so method order does
    not bias the thermal state;
  * results go to results/power/ with a .system.json sidecar and a per-sample trace CSV.

    # on the Pi, mains power (official 27 W supply), nothing else running, 1 min idle first
    python src/pi_power_bench.py --images data/Color250_rgb --sizes 160,224,256,512 --duration 60 \
        --methods bt709,ours_fast,ours_lite_fast,lu_rt_brief_fast,cv2decolor

Reported per method x size: median / p95 / mean ms, fps, mean board power, idle power,
energy per frame (total and above idle), peak temperature, ARM clock, RSS, throttle bits.
Board power is an on-board rail-sum ESTIMATE, not a lab wall-power reading: say so when
quoting absolute watts, and lead with the relative energy.
"""
import sys


def _pre(flag, default):
    for i, t in enumerate(sys.argv):
        if t == flag and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if t.startswith(flag + "="):
            return t.split("=", 1)[1]
    return default


import device                                     # noqa: E402  (stdlib + psutil only)
_INFO = device.detect()
_PLAN = device.plan(_INFO, mode="benchmark", threads=int(_pre("--threads", "1")))
device.apply(_PLAN)                               # pins numpy/OpenCV BEFORE they load

import argparse, csv, gc, glob, os, re, subprocess, threading, time   # noqa: E402,E401

import numpy as np                                # noqa: E402
import cv2                                        # noqa: E402

import threads                                    # noqa: E402
threads.apply_runtime(_PLAN.threads_per_worker)
import paths                                      # noqa: E402
import pipeline                                   # noqa: E402
import timing                                     # noqa: E402


# ------------------------------------------------------------------ telemetry
def _vcgencmd(*args):
    try:
        return subprocess.run(["vcgencmd", *args], text=True, capture_output=True,
                              timeout=5).stdout
    except Exception:
        return ""


_RAIL = re.compile(r"^\s*(\S+?)_([AV])\s+\w+\s*\(\d+\)\s*=\s*([\d.]+)", re.M)


def read_power_w(out=None):
    """Sum V*I over PMIC rails -> approximate board power (W). None if unavailable."""
    out = _vcgencmd("pmic_read_adc") if out is None else out
    if not out.strip():
        return None
    rails = {}
    for name, kind, val in _RAIL.findall(out):
        rails.setdefault(name, {})[kind] = float(val)
    p = sum(d["A"] * d["V"] for d in rails.values() if "A" in d and "V" in d)
    return p if p > 0 else None


def read_temp_c():
    m = re.search(r"temp=([\d.]+)", _vcgencmd("measure_temp"))
    return float(m.group(1)) if m else None


def read_throttled():
    m = re.search(r"throttled=(0x[0-9a-fA-F]+)", _vcgencmd("get_throttled"))
    return int(m.group(1), 16) if m else None


def read_arm_mhz():
    m = re.search(r"=(\d+)", _vcgencmd("measure_clock", "arm"))
    return int(m.group(1)) / 1e6 if m else None


def read_rss_mb():
    try:
        for line in open("/proc/self/status"):
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024.0
    except Exception:
        return None
    return None


def decode_throttle(v):
    if v is None:
        return "n/a"
    if v == 0:
        return "0x0 (clean)"
    bits = {0: "under-volt now", 1: "freq-capped now", 2: "throttled now", 3: "soft-temp now",
            16: "under-volt occurred", 17: "freq-cap occurred", 18: "throttle occurred",
            19: "soft-temp occurred"}
    on = [t for b, t in bits.items() if v & (1 << b)]
    return f"{hex(v)} ({'; '.join(on)})"


class Telemetry(threading.Thread):
    """Samples power / temperature / ARM clock / RSS every `period` s on its own thread,
    so the vcgencmd subprocess calls never land inside a timed frame."""

    def __init__(self, period=0.5):
        super().__init__(daemon=True)
        self.period, self.samples, self.tag, self.running = period, [], "idle", True

    def run(self):
        while self.running:
            t = time.perf_counter()
            self.samples.append((t, self.tag, read_power_w(), read_temp_c(), read_arm_mhz(),
                                 read_rss_mb()))
            time.sleep(max(0.0, self.period - (time.perf_counter() - t)))

    def window(self, tag, skip_s=2.0):
        """Samples with this tag, minus the first `skip_s` seconds (ramp-up)."""
        rows = [s for s in self.samples if s[1] == tag]
        if rows:
            t0 = rows[0][0]
            rows = [s for s in rows if s[0] - t0 >= skip_s] or rows
        return rows

    def stop(self):
        self.running = False
        self.join(timeout=10)


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return float(np.mean(xs)) if xs else None


def _max(xs):
    xs = [x for x in xs if x is not None]
    return max(xs) if xs else None


# ------------------------------------------------------------------ frames + methods
def make_frames(size, images, n):
    """n uint8 RGB frames at size x size: real images if given, else smooth synthetic ones."""
    files = []
    if images:
        if os.path.isdir(images):
            for ext in ("png", "jpg", "jpeg", "bmp", "tif", "ppm"):
                files += glob.glob(os.path.join(images, "**", f"*.{ext}"), recursive=True)
        else:
            files = [ln.strip() for ln in open(images) if ln.strip() and not ln.startswith("#")]
        files = sorted(files)[:n]
    if files:
        out = [cv2.cvtColor(cv2.resize(cv2.imread(f), (size, size), interpolation=cv2.INTER_AREA),
                            cv2.COLOR_BGR2RGB) for f in files]
        return out, f"{len(out)} images from {images}"
    print("[warn] no --images: using synthetic colour gradients. Use real images for numbers to report.")
    rng = np.random.default_rng(1)
    yy, xx = np.mgrid[0:size, 0:size] / max(1, size - 1)
    out = []
    for _ in range(n):
        ph = rng.random(3) * 6
        im = np.stack([0.5 + 0.5 * np.sin(4 * xx + ph[0]), 0.5 + 0.5 * np.sin(5 * yy + ph[1]),
                       0.5 + 0.5 * np.sin(3 * (xx + yy) + ph[2])], -1)
        out.append((im * 255).astype(np.uint8))
    return out, f"{n} synthetic frames"


def get_method(name, weights, lite=None):
    """(callable uint8 RGB -> gray, Decolorizer or None). ours / ours_lite = the frozen method / its RGB-only
    variant; _fast = the same outputs through fastpath.py; ours_f32 = float32 cue maths."""
    if name in ("ours", "ours_f32", "ours_fast", "ours_lite", "ours_lite_fast"):
        f = lite if "_lite" in name else weights
        if not f:
            raise ValueError(f"{name} needs --weights-lite")
        dec = pipeline.Decolorizer.load(f, precision="float32" if name == "ours_f32" else "float64", fast=name.endswith("_fast"))
        if name.endswith("_fast") and dec.fast is None:
            raise ValueError(f"the fast path does not apply to {f}")
        return dec, dec
    from decolorizers import get_any
    return get_any(name), None


# ------------------------------------------------------------------ bench loop
def bench(name, fn, frames, duration, tel, warmup=10):
    for w in range(warmup):
        fn(frames[w % len(frames)])
    thr0 = read_throttled()
    tel.tag = name
    ms = []
    gc.collect()
    gc.disable()
    try:
        t_start = time.perf_counter()
        t_end = t_start + duration
        k = 0
        while time.perf_counter() < t_end:
            t0 = time.perf_counter_ns()
            fn(frames[k % len(frames)])
            ms.append((time.perf_counter_ns() - t0) / 1e6)
            k += 1
        wall = time.perf_counter() - t_start
    finally:
        gc.enable()
    tel.tag = "between"
    s = timing.summarize(ms)
    win = tel.window(name)
    return dict(s, frames=len(ms), wall_s=wall, mean_wall_ms=wall / len(ms) * 1e3,
                power_w=_mean([x[2] for x in win]), temp_peak_c=_max([x[3] for x in win]),
                arm_mhz=_mean([x[4] for x in win]), rss_mb=_max([x[5] for x in win]),
                thr_start=thr0, thr_end=read_throttled())


def fmt(v, spec):
    return "n/a" if v is None else format(v, spec)


def main():
    ap = argparse.ArgumentParser(description="sustained latency / power / thermal bench (v2)")
    fz = lambda n: str(paths.FROZEN / n) if (paths.FROZEN / n).exists() else n
    ap.add_argument("--weights", default=fz("final_np.npz"), help="frozen .npz ")
    ap.add_argument("--weights-lite", default=fz("lite_np.npz"), help="frozen RGB-only variant")
    ap.add_argument("--images", default=None, help="image folder or list file (real frames)")
    ap.add_argument("--n-images", type=int, default=8, help="frames cycled through")
    ap.add_argument("--sizes", default="224", help="comma list, e.g. 160,224,256")
    ap.add_argument("--duration", type=float, default=60.0, help="seconds per method and size")
    ap.add_argument("--idle", type=float, default=15.0, help="idle-baseline seconds (0 = skip)")
    ap.add_argument("--cooldown", type=float, default=20.0, help="seconds between methods")
    ap.add_argument("--methods", default="ours_fast",
                    help="comma list: ours_fast,ours_lite_fast,ours,bt709,cv2decolor,lu_rt_brief_fast,...")
    ap.add_argument("--threads", type=int, default=1, help="1 (default) or 0 = library defaults")
    ap.add_argument("--stage-n", type=int, default=100, help="calls per stage for the split")
    ap.add_argument("--label", default=None, help="device label in file names (default: detected)")
    ap.add_argument("--no-power", action="store_true", help="measure although no power readings are found")
    ap.add_argument("--test-power", action="store_true", help="print one power reading and end")
    a = ap.parse_args()
    raw = _vcgencmd("pmic_read_adc")
    if a.test_power:
        w = read_power_w(raw)
        print(raw.rstrip() or "(vcgencmd pmic_read_adc printed nothing)")
        print("board power now: " + (f"{w:.2f} W -- power works, start the full run" if w else
                                     "NOT FOUND in the lines above "))
        return

    label = a.label or _INFO.label()
    print(device.summary(_INFO, _PLAN))
    if read_power_w() is None:
        print("[info] no PMIC rails (not a Pi 5, or old firmware): power and energy will read n/a; "
              "latency, temperature (Pi) and memory still work.")
        if _INFO.kind == "raspberry_pi" and not a.no_power:
            raise SystemExit("stopped: this is a Raspberry Pi, but `vcgencmd pmic_read_adc` gave no readings that this script "
                             "can read.\nRun  python src/pi_power_bench.py --test-power  and look at its output. "
                             "(--no-power measures without power.)\nIt printed:\n" + (raw[:600] or "(nothing)"))
    thr = read_throttled()
    if thr is not None and thr & 0x10001:
        print(f"[WARN] under-voltage seen ({decode_throttle(thr)}): use the official 27 W supply, "
              "or the Pi will throttle and the numbers are not reportable.")

    tel = Telemetry()
    tel.start()
    p_idle = None
    if a.idle > 0:
        print(f"\nidle baseline: {a.idle:.0f} s ...")
        time.sleep(a.idle)
        p_idle = _mean([x[2] for x in tel.window("idle", skip_s=1.0)])
        print(f"   idle board power = {fmt(p_idle, '.2f')} W")

    methods = [m.strip() for m in a.methods.split(",") if m.strip()]
    sizes = [int(s) for s in a.sizes.split(",")]
    rows, stages = [], []
    first = True
    for size in sizes:
        frames, src = make_frames(size, a.images, a.n_images)
        for m in methods:
            if not first and a.cooldown > 0:
                time.sleep(a.cooldown)
            first = False
            try:
                fn, dec = get_method(m, a.weights, a.weights_lite)
            except Exception as e:
                print(f"   [skip {m}: {type(e).__name__}: {e}]")
                continue
            t_start = read_temp_c()
            print(f"\n=== {m} @ {size}x{size} for {a.duration:.0f} s  (start temp {fmt(t_start, '.1f')} C) ===")
            r = bench(m, fn, frames, a.duration, tel)
            r.update(method=m, size=size, temp_start_c=t_start, p_idle=p_idle)
            r["energy_mj"] = r["power_w"] * r["mean_wall_ms"] if r["power_w"] is not None else None
            r["energy_above_idle_mj"] = ((r["power_w"] - p_idle) * r["mean_wall_ms"]
                                         if r["power_w"] is not None and p_idle is not None else None)
            rows.append(r)
            print(f"   median {r['median_ms']:.2f} ms  p95 {r['p95_ms']:.2f} ms  "
                  f"({1000 / r['mean_wall_ms']:.1f} fps sustained)"
                  + ("   THROTTLE FLAG (drift)" if r["throttle_flag"] else ""))
            print(f"   power {fmt(r['power_w'], '.2f')} W (idle {fmt(p_idle, '.2f')})   "
                  f"energy/frame {fmt(r['energy_mj'], '.1f')} mJ total, "
                  f"{fmt(r['energy_above_idle_mj'], '.1f')} mJ above idle")
            print(f"   temp peak {fmt(r['temp_peak_c'], '.1f')} C   ARM {fmt(r['arm_mhz'], '.0f')} MHz   "
                  f"RSS {fmt(r['rss_mb'], '.0f')} MB   throttled {decode_throttle(r['thr_end'])}")
            if dec is not None:                    # per-stage split on the deployed path
                parts = []
                for stage, sfn, inputs in dec.stage_fns(frames):
                    s = timing.summarize(timing.time_calls(sfn, inputs, warmup=10, n=a.stage_n))
                    stages.append(dict(method=m, size=size, stage=stage, **s))
                    parts.append(f"{stage} {s['median_ms']:.2f}")
                print("   per-stage median ms: " + " | ".join(parts))
    tel.stop()

    out_dir = paths.results_dir("power")
    stamp = time.strftime("%Y%m%d-%H%M")
    base = out_dir / f"power_{label}_{_PLAN.threads_per_worker or 'all'}t_{stamp}"
    if raw.strip():
        with open(f"{base}_pmic.txt", "w") as fh:
            fh.write(raw)
    cols = ["method", "size", "frames", "median_ms", "p95_ms", "mean_ms", "mean_wall_ms",
            "power_w", "p_idle", "energy_mj", "energy_above_idle_mj", "temp_start_c",
            "temp_peak_c", "arm_mhz", "rss_mb", "throttle_flag", "drift_last_vs_first_quarter"]
    with open(f"{base}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols + ["throttled_end"])
        for r in rows:
            w.writerow([("" if r.get(c) is None else
                         (f"{r[c]:.4f}" if isinstance(r[c], float) else r[c])) for c in cols]
                       + [hex(r["thr_end"]) if r["thr_end"] is not None else ""])
    if stages:
        with open(f"{base}_stages.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            keys = ["method", "size", "stage", "median_ms", "p95_ms", "mean_ms", "n"]
            w.writerow(keys)
            for s in stages:
                w.writerow([s[k] if not isinstance(s[k], float) else f"{s[k]:.4f}" for k in keys])
    with open(f"{base}_trace.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_s", "phase", "power_w", "temp_c", "arm_mhz", "rss_mb"])
        t0 = tel.samples[0][0] if tel.samples else 0
        for s in tel.samples:
            w.writerow([f"{s[0] - t0:.2f}", s[1]] + ["" if v is None else f"{v:.3f}" for v in s[2:]])
    info = timing.system_info()
    info.update(frames=src, threads_plan=_PLAN.threads_per_worker, idle_s=a.idle,
                cooldown_s=a.cooldown, duration_s=a.duration, weights=a.weights)
    timing.write_sidecar(f"{base}.csv", info)

    if len(rows) > 1 and all(r["energy_above_idle_mj"] for r in rows):
        print("\nrelative energy per frame above idle (lower is better):")
        for size in sizes:
            grp = [r for r in rows if r["size"] == size]
            ref = next((r for r in grp if r["method"] == "bt709"), grp[0])
            for r in grp:
                print(f"   {size}px {r['method']:12} {r['energy_above_idle_mj']:.2f} mJ   "
                      f"({r['energy_above_idle_mj'] / ref['energy_above_idle_mj']:.2f}x {ref['method']})")
    print(f"\nwrote {base}.csv (+ _stages.csv, _trace.csv, .system.json)")


if __name__ == "__main__":
    main()
