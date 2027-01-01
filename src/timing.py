"""Latency measurement done one way, everywhere (PC, laptop, Raspberry Pi 5).

Protocol:
  * wall-clock time per call with time.perf_counter_ns (NOT process_time, which sums CPU
    time across threads and is not latency);
  * W warm-up calls discarded (lazy init, caches, CPU frequency ramp-up);
  * N timed calls, each timed individually, so we report a DISTRIBUTION:
    median and 95th percentile (headline), plus mean, s.d., min, max;
  * Python's garbage collector paused during the timed loop (GC pauses are not part of
    the method's cost);
  * a drift check: if the median of the last quarter of calls is >10 % slower than the
    first quarter, the machine was throttling (thermal or power) and the run is flagged;
  * the system state (CPU, frequency, power plan, thread pools) is saved with the result.

Import order matters for thread pinning -- see threads.py.
"""
import gc
import json
import os
import platform
import subprocess
import sys
import time

import numpy as np


def time_calls(fn, inputs, warmup=20, n=200):
    """Call fn(x) cycling over `inputs`; return per-call latencies in milliseconds."""
    k = len(inputs)
    for w in range(warmup):
        fn(inputs[w % k])
    out = np.empty(n, np.float64)
    gc_was_enabled = gc.isenabled()
    gc.collect()
    gc.disable()
    try:
        for i in range(n):
            x = inputs[i % k]
            t0 = time.perf_counter_ns()
            fn(x)
            out[i] = (time.perf_counter_ns() - t0) / 1e6
    finally:
        if gc_was_enabled:
            gc.enable()
    return out


def summarize(ms):
    """Distribution summary of per-call latencies (ms)."""
    ms = np.asarray(ms, np.float64)
    q = len(ms) // 4 or 1
    first, last = float(np.median(ms[:q])), float(np.median(ms[-q:]))
    drift = (last - first) / first if first > 0 else 0.0
    med = float(np.median(ms))
    return {
        "n": int(len(ms)),
        "median_ms": med,
        "p95_ms": float(np.percentile(ms, 95)),
        "mean_ms": float(ms.mean()),
        "sd_ms": float(ms.std(ddof=1)) if len(ms) > 1 else 0.0,
        "min_ms": float(ms.min()),
        "max_ms": float(ms.max()),
        "fps_at_median": (1000.0 / med) if med > 0 else float("inf"),
        "drift_last_vs_first_quarter": drift,
        "throttle_flag": bool(drift > 0.10),
    }


def _powercfg():
    """Windows active power plan (affects turbo/boost). None elsewhere."""
    if platform.system() != "Windows":
        return None
    try:
        r = subprocess.run(["powercfg", "/getactivescheme"], capture_output=True,
                           text=True, timeout=5)
        return r.stdout.strip() or None
    except Exception:
        return None


def _pi_throttled():
    """Raspberry Pi: vcgencmd get_throttled (0x0 = never throttled). None elsewhere."""
    try:
        r = subprocess.run(["vcgencmd", "get_throttled"], capture_output=True,
                           text=True, timeout=3)
        return r.stdout.strip() or None
    except Exception:
        return None


def system_info():
    """Hardware/software state to store beside every timing CSV."""
    info = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "host": platform.node(),
        "os": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "argv": " ".join(sys.argv),
    }
    for mod in ("cv2", "torch", "PIL"):
        try:
            m = __import__(mod)
            info[mod] = getattr(m, "__version__", "?")
        except Exception:
            info[mod] = None
    try:
        import psutil
        info["cpu_logical"] = psutil.cpu_count(logical=True)
        info["cpu_physical"] = psutil.cpu_count(logical=False)
        f = psutil.cpu_freq()
        info["cpu_freq_mhz"] = None if f is None else {"current": f.current, "min": f.min, "max": f.max}
        b = getattr(psutil, "sensors_battery", lambda: None)()
        info["on_battery"] = None if b is None else (not b.power_plugged)
        info["battery_percent"] = None if b is None else b.percent
    except Exception:
        info["cpu_logical"] = os.cpu_count()
    info["power_plan"] = _powercfg()
    info["pi_throttled"] = _pi_throttled()
    try:
        import threads
        info["threads"] = threads.report()
    except Exception:
        pass
    return info


def write_sidecar(csv_path, info):
    """Save system_info next to a CSV as <name>.system.json."""
    root, _ = os.path.splitext(str(csv_path))
    with open(root + ".system.json", "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=1, default=str)
    return root + ".system.json"
