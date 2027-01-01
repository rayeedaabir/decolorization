"""device_tables.py -- the PC / laptop / Raspberry Pi table, from the CSVs those runs wrote.

After the results of the laptop and the Pi are copied into results/ of the PC:
    python src/device_tables.py        # paper_tables.py also calls it
Reads timing/bench_*.csv, power/power_*.csv, live/*_fps_log.csv, DEVICES/check_*.csv; writes DEVICES/table.md
and DEVICES/latency.csv, power.csv, live.csv. Nothing is measured here.
"""
import csv
import re

import numpy as np

import paths

R = paths.RESULTS
ORDER = ("pc", "laptop", "pi5", "pi", "device")
NAMES = {"pc": "PC", "laptop": "Laptop", "pi5": "Raspberry Pi 5", "pi": "Raspberry Pi"}
METHODS = ("bt709", "bt709stretch", "ours", "ours_fast", "ours_lite", "ours_lite_fast", "lu_rt", "lu_rt_brief", "lu_rt_brief_fast",
           "cv2decolor", "gpep_copd", "dcn_a")


def rd(f):
    with open(f, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def dev(label):
    return re.split(r"[-_]", label.lower())[0]


def rank(d):
    return ORDER.index(d) if d in ORDER else len(ORDER)


def latency():
    """(device, method, size) -> one-thread whole-frame row of the newest session that measured it."""
    best = {}
    for f in sorted((R / "timing").glob("bench_*.csv")) if (R / "timing").exists() else []:
        stamp = f.stem.rsplit("_", 1)[1]
        for r in rd(f):
            if r["stage"] != "total" or r["threads"] != "1" or r["label"] == "pc-GPU":
                continue
            k = (dev(r["label"]), r["method"], int(r["size"]))
            v = (int(r["n"]), stamp)                      # the run with more timed calls, then the newer one
            if k not in best or v >= best[k][0]:
                best[k] = (v, dict(device=k[0], method=k[1], size=k[2], median_ms=float(r["median_ms"]), p95_ms=float(r["p95_ms"]),
                                   fps=float(r["fps_at_median"]), n=v[0], drift=r["throttle_flag"], file=f.name))
    return [best[k][1] for k in sorted(best, key=lambda k: (k[2], METHODS.index(k[1]) if k[1] in METHODS else 99, rank(k[0])))]


def power():
    rows, seen = [], {}
    for f in sorted((R / "power").glob("power_*t_*.csv")) if (R / "power").exists() else []:
        if f.stem.endswith(("_stages", "_trace")):
            continue
        d = dev(f.stem.split("_")[1])
        for r in rd(f):
            seen[(d, r["method"], int(r["size"]))] = dict(r, device=d, file=f.name)          # newest last
    for k in sorted(seen, key=lambda k: (rank(k[0]), k[2], METHODS.index(k[1]) if k[1] in METHODS else 99)):
        rows.append(seen[k])
    return rows


def live():
    rows = []
    for f in sorted((R / "live").glob("*_fps_log.csv")) if (R / "live").exists() else []:
        q = rd(f)
        if len(q) < 30:
            continue
        cols = {c: i for i, c in enumerate(q[0])}
        t = [k for k in cols if k.startswith("wall")][0]
        sec = lambda c: np.array([float(r[c]) for r in q[10:] if r.get(c) not in (None, "", "nan")])
        pick = lambda key: next((c for c in cols if c.startswith(key)), None)
        T = float(q[-1][t]) - float(q[0][t])
        first, last = int(q[0]["source_seq"]), int(q[-1]["source_seq"])
        row = {"file": f.name.replace("_fps_log.csv", ""), "device": dev(f.name), "source": f.stem.split("_")[2],
               "frames": len(q), "seconds": T, "source_fps": (last - first) / T if T > 0 else float("nan"),
               "processed_fps": (len(q) - 1) / T if T > 0 else float("nan"),
               "dropped": sum(int(r["dropped_before"]) for r in q), "proc_px": q[-1].get(pick("proc") or "", "")}
        for m in ("bt709", "ours", "rival"):
            c = pick(m)
            v = sec(c) if c else np.array([])
            row[f"{m}_ms"] = float(np.median(v) * 1e3) if len(v) else float("nan")
        c = pick("temp")
        v = sec(c) if c else np.array([])
        row["temp_max_c"] = float(v.max()) if len(v) else float("nan")
        rows.append(row)
    return sorted(rows, key=lambda r: (rank(r["device"]), r["file"]))


def write(name, rows):
    if rows:
        with open(paths.results_dir("DEVICES") / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)


def main():
    lat, pw, lv = latency(), power(), live()
    ck = [f for f in sorted((R / "DEVICES").glob("check_*.csv"))] if (R / "DEVICES").exists() else []
    if not (ck or pw or lv or any(r["device"] != "pc" for r in lat)):
        return                                                            # nothing from the laptop or the Pi yet
    write("latency.csv", lat), write("power.csv", pw), write("live.csv", lv)
    num = lambda v, f: "—" if v in (None, "") or not np.isfinite(float(v)) else format(float(v), f)
    L = ["# DEVICES -- PC, laptop and Raspberry Pi 5", "", "_device_tables.py: compiled from the CSVs of bench_pipeline.py, pi_power_bench.py, live_demo.py and device_check.py._"]
    if ck:
        L += ["", "## Same output on every device", "", "| Device | Comparisons | Fast path: different picks | Largest grey difference | Against the PC: different picks | Largest grey difference, same pick |", "|---|---|---|---|---|---|"]
        for f in sorted(ck, key=lambda f: rank(dev(f.stem.split("_", 1)[1]))):
            q = rd(f)
            pc = [r for r in q if r["pc_same_pick"] != ""]
            same = [float(r["pc_max_difference"]) for r in pc if r["pc_same_pick"] == "1"]
            L.append(f"| {NAMES.get(dev(q[0]['device']), q[0]['device'])} | {len(q)} | {sum(r['fast_same_pick'] != '1' for r in q)} | {max(float(r['fast_max_difference']) for r in q):.1e} | "
                     + (f"{sum(r['pc_same_pick'] != '1' for r in pc)} | {max(same):.1e} |" if same else "(reference) | — |"))
    devs = sorted({r["device"] for r in lat}, key=rank)
    D = {(r["device"], r["method"], r["size"]): r for r in lat}
    L += ["", "## Latency, one thread: median ms per frame (95th percentile)", "", "| Size (px) | Method | " + " | ".join(NAMES.get(d, d) for d in devs) + " |", "|---|---|" + "---|" * len(devs)]
    for size, m in dict.fromkeys((r["size"], r["method"]) for r in lat):
        c = [D.get((d, m, size)) for d in devs]
        L.append(f"| {size} | {m} | " + " | ".join(f"{x['median_ms']:.2f} ({x['p95_ms']:.2f}){' *' if x['drift'] == 'True' else ''}" if x else "—" for x in c) + " |")
    L += ["", "\\* the run slowed by more than 10 % from start to end."]
    if pw:
        L += ["", "## Power on the device (sustained)", "", "| Device | Size (px) | Method | Median ms | Board power (W) | Idle (W) | Energy per frame (mJ) | Above idle (mJ) | Peak temperature (°C) | Clock (MHz) | Memory (MB) | Throttled |", "|" + "---|" * 12]
        for r in pw:
            L.append(f"| {NAMES.get(r['device'], r['device'])} | {r['size']} | {r['method']} | {num(r['median_ms'], '.2f')} | {num(r['power_w'], '.2f')} | {num(r['p_idle'], '.2f')} | {num(r['energy_mj'], '.1f')} | "
                     f"{num(r['energy_above_idle_mj'], '.1f')} | {num(r['temp_peak_c'], '.1f')} | {num(r['arm_mhz'], '.0f')} | {num(r['rss_mb'], '.0f')} | {r.get('throttled_end') or '—'} |")
    if lv:
        L += ["", "## Live and clip runs", "", "| Run | Device | Source | Frames | Seconds | Source frames/s | Processed frames/s | Dropped | Width (px) | BT.709 ms | Ours ms | Rival ms | Max temperature (°C) |", "|" + "---|" * 13]
        for r in lv:
            L.append(f"| {r['file']} | {NAMES.get(r['device'], r['device'])} | {r['source']} | {r['frames']} | {r['seconds']:.1f} | {num(r['source_fps'], '.1f')} | {num(r['processed_fps'], '.1f')} | "
                     f"{r['dropped']} | {r['proc_px']} | {num(r['bt709_ms'], '.2f')} | {num(r['ours_ms'], '.2f')} | {num(r['rival_ms'], '.2f')} | {num(r['temp_max_c'], '.1f')} |")
        L += ["", "Source: clip = every frame of the clip once; clip-rt = the clip played in real time; cam = USB webcam; picam = Pi camera. In 'clip' runs the source waits for the program, so its rate is the processing rate."]
    (paths.results_dir("DEVICES") / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
