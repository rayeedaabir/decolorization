"""Know what machine we are on, and use only as much of it as the job needs.

Import and call BEFORE numpy / cv2 / torch (it uses only the standard library and psutil):

    import device
    info = device.detect()                        # desktop / laptop / raspberry_pi, cores, RAM, battery
    plan = device.plan(info, mode="realtime")     # threads, workers, priority, resolution policy
    device.apply(plan)                            # pins threads + sets process priority
    import numpy as np, cv2                       # pools now sized by the plan

Modes
-----
benchmark  Fixed, reproducible conditions for numbers that are reported. NEVER adapts to
           the device: 1 compute thread (or library defaults for the all-threads rows),
           normal priority. Auto-tuning here would make PC, laptop and Pi incomparable.
realtime   Live video. One compute thread + one capture thread. Picks the largest
           processing resolution that meets the frame-rate target with headroom
           (calibrate_resolution), then keeps it there. On a PC/laptop the process runs at
           below-normal priority so other programs stay responsive; on a Raspberry Pi it is
           the dedicated job and runs at normal priority with a tighter headroom.
batch      Offline work over many images (oracle search, scoring a dataset): several worker
           processes, one thread each. Leaves cores free on a PC/laptop (multitasking);
           uses all cores on a Pi; uses one worker on a laptop running on battery.

Why "one compute thread" and not "all cores": on the PC, all-threads was no faster than
one thread for this pipeline (256 px: 10.71 ms with 1 thread, 11.19 ms with all), because
its per-frame work is element-wise numpy arithmetic that runs on one core anyway; extra
threads only add hand-off overhead and take cores away from everything else. Throughput
across MANY images does scale with cores -- that is what the batch mode's worker processes
are for.
"""
import os
import platform
import sys
from dataclasses import dataclass, field, asdict


# ------------------------------------------------------------------------- detection
@dataclass
class DeviceInfo:
    kind: str                      # "raspberry_pi" | "laptop" | "desktop"
    model: str                     # e.g. "Raspberry Pi 5 Model B Rev 1.0" or CPU name
    os: str
    arch: str
    physical_cores: int
    logical_cores: int
    ram_gb: float
    has_battery: bool
    on_battery: bool

    def label(self):
        return {"raspberry_pi": "pi5" if "Pi 5" in self.model else "pi",
                "laptop": "laptop", "desktop": "pc"}.get(self.kind, "device")


def _pi_model():
    for p in ("/sys/firmware/devicetree/base/model", "/proc/device-tree/model"):
        try:
            with open(p, "rb") as fh:
                m = fh.read().decode(errors="ignore").strip("\x00 \n")
                if "Raspberry Pi" in m:
                    return m
        except OSError:
            pass
    return None


def _cpu_name():
    if platform.system() == "Windows":
        try:
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        except Exception:
            pass
    try:
        with open("/proc/cpuinfo") as fh:
            for ln in fh:
                if ln.lower().startswith(("model name", "hardware")):
                    return ln.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def detect():
    """Identify the machine using only the standard library and psutil (no numpy)."""
    logical = os.cpu_count() or 1
    physical, ram, has_batt, on_batt = logical, 0.0, False, False
    try:
        import psutil
        physical = psutil.cpu_count(logical=False) or logical
        ram = psutil.virtual_memory().total / 2 ** 30
        b = psutil.sensors_battery()
        if b is not None:
            has_batt, on_batt = True, not b.power_plugged
    except Exception:
        pass
    pi = _pi_model()
    kind = "raspberry_pi" if pi else ("laptop" if has_batt else "desktop")
    return DeviceInfo(kind=kind, model=pi or _cpu_name(), os=platform.platform(),
                      arch=platform.machine(), physical_cores=int(physical),
                      logical_cores=int(logical), ram_gb=round(ram, 1),
                      has_battery=has_batt, on_battery=on_batt)


# ------------------------------------------------------------------------- planning
@dataclass
class ResourcePlan:
    mode: str
    device: str
    threads_per_worker: int        # 0 = library defaults (all-threads benchmark rows only)
    workers: int                   # processes (batch mode); 1 otherwise
    priority: str                  # "below_normal" | "normal"
    target_fps: float              # realtime only
    headroom: float                # realtime: use at most this fraction of the frame budget
    sizes: tuple                   # realtime: candidate processing resolutions, largest first
    notes: list = field(default_factory=list)


def plan(info=None, mode="realtime", threads=None, target_fps=None, workers=None):
    """Decide threads / workers / priority / resolution policy for this device and mode.
    Explicit arguments always override the automatic choice."""
    info = info or detect()
    notes = []
    if mode == "benchmark":
        p = ResourcePlan("benchmark", info.label(), 1 if threads is None else int(threads), 1,
                         "normal", 0.0, 1.0, (), notes)
        notes.append("fixed conditions for reported numbers -- not adapted to the device")
        return p

    pi = info.kind == "raspberry_pi"
    if mode == "realtime":
        fps = target_fps or (15.0 if pi else 30.0)
        head = 0.85 if pi else 0.60          # PC/laptop keeps 40% of one core free per frame
        prio = "normal" if pi else "below_normal"
        if info.on_battery:
            head = min(head, 0.50)
            notes.append("on battery: tighter headroom, smaller resolution")
        notes.append("1 compute thread + 1 capture thread; resolution chosen by calibration")
        return ResourcePlan("realtime", info.label(), 1 if threads is None else int(threads), 1,
                            prio, fps, head, (256, 224, 192, 160, 128, 96), notes)

    if mode == "batch":
        phys = max(1, info.physical_cores)
        if pi:
            w = phys                                  # dedicated device: all cores
            prio = "normal"
        elif info.on_battery:
            w, prio = 1, "below_normal"
            notes.append("on battery: one worker")
        else:
            w = max(1, phys - 2) if phys > 2 else 1   # leave 2 cores for everything else
            prio = "below_normal"
        if workers:
            w = int(workers)
        notes.append(f"{w} worker process(es) x 1 thread; {'all' if pi else 'spare'} cores")
        return ResourcePlan("batch", info.label(), 1 if threads is None else int(threads), w,
                            prio, 0.0, 1.0, (), notes)
    raise ValueError(f"unknown mode {mode!r}")


# ------------------------------------------------------------------------- applying
def set_priority(level):
    """'below_normal' keeps the desktop responsive; 'normal' leaves it unchanged."""
    if level == "normal":
        return "normal"
    try:
        import psutil
        p = psutil.Process()
        if platform.system() == "Windows":
            p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        else:
            p.nice(min(19, max(p.nice(), 5)))
        return level
    except Exception:
        return "unchanged (psutil unavailable)"


def apply(p):
    """Pin thread pools (must run before numpy/cv2/torch import) and set priority."""
    import threads
    threads.pin(p.threads_per_worker)
    applied = set_priority(p.priority)
    return applied


# ------------------------------------------------------------------------- realtime helpers
def calibrate_resolution(process_frame, make_frame, plan_, n=25, warmup=5):
    """Pick the largest size whose median per-frame time fits target budget * headroom.

    process_frame(frame) runs the full per-frame work; make_frame(size) returns a test frame.
    Returns (size, {size: median_ms}). Needs numpy (call after apply())."""
    import time
    budget_ms = 1000.0 / plan_.target_fps * plan_.headroom
    measured = {}
    for s in plan_.sizes:
        f = make_frame(s)
        for _ in range(warmup):
            process_frame(f)
        ts = []
        for _ in range(n):
            t0 = time.perf_counter()
            process_frame(f)
            ts.append((time.perf_counter() - t0) * 1000.0)
        ts.sort()
        measured[s] = ts[len(ts) // 2]
        if measured[s] <= budget_ms:
            return s, measured
    return plan_.sizes[-1], measured


def pi_temperature_c():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as fh:
            return int(fh.read().strip()) / 1000.0
    except Exception:
        return None


def summary(info, p):
    lines = [f"device : {info.kind} ({info.model}), {info.physical_cores} cores / "
             f"{info.logical_cores} threads, {info.ram_gb} GB RAM"
             + (", ON BATTERY" if info.on_battery else ""),
             f"mode   : {p.mode}  threads/worker={p.threads_per_worker or 'default'}  "
             f"workers={p.workers}  priority={p.priority}"]
    if p.mode == "realtime":
        lines.append(f"target : {p.target_fps:.0f} fps, use <= {p.headroom:.0%} of each frame's budget")
    lines += [f"note   : {n}" for n in p.notes]
    return "\n".join(lines)


if __name__ == "__main__":
    i = detect()
    for m in ("benchmark", "realtime", "batch"):
        print(summary(i, plan(i, m)), "\n")
    print(asdict(i))
