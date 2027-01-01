# D19 -- Temporal smoothing on the fixed clip

_video_runtime.py; 924 frames of demo_clip_640.mp4 at 256 px wide; frozen model; E = full metric per frame. Added ms = median time of the smoothing step alone. Written 16 Dec 2026 21:11._

| smoothing | frames | switches_per_100 | mean_E_per_frame | added_ms | visible_flicker |
|---|---|---|---|---|---|
| None (reference) | 924 | 1.95 | 0.9294 | 0.0048 | judge by eye (live_demo.py --smooth ... --record) |
| EMA on Lu's energies (alpha = 0.5) | 924 | 1.083 | 0.9294 | 0.0075 | judge by eye (live_demo.py --smooth ... --record) |
| EMA on Lu's energies (alpha = 0.8) | 924 | 0.6501 | 0.9295 | 0.0075 | judge by eye (live_demo.py --smooth ... --record) |
| Hysteresis (switch only if the new winner leads by > 10 % of the frame's score range) | 924 | 0 | 0.9297 | 0.0106 | judge by eye (live_demo.py --smooth ... --record) |
