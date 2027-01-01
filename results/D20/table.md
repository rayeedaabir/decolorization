# D20 -- Resolution of the chroma cue's statistics

_d20_cue_resolution.py, 14 Dec 2026 02:18; 1265 development images at native resolution (2085 image-seed rows: REF's held-out rows, seeds [0, 1, 2, 3, 4]); REF's chosen prototype per image and seed, so only the chroma cue differs; E, CCPR, CCFR with tau 1-40 and 4000 pairs, CCPR-iso dL* <= 2, at native resolution. Chroma ms: median of 20 calls, one thread, first 8 DIV2K development images (3.0 MP on average)._

| Arm | Realized E (native) | dE vs native [95 % CI] | CCPR | CCFR | CCPR-iso | BT.709 E | Gain vs BT.709 | Axis sign flipped (% images) | Chroma px outside [0,1] before clip (%) | Chroma-cue ms (native, 1 thread) | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Native resolution (reference: the deployed pipeline)** | 0.8709 ± 0.0031 | — | 0.8023 | 0.9796 | 0.1501 | 0.8461 | +2.92 % | 0.0 | 0.000 | 203.15 | — | — | — |
| Statistics from a 256x256 copy | 0.8722 ± 0.0031 | +0.0014 [0.0008, 0.0021] | 0.8041 | 0.9788 | 0.1523 | 0.8461 | +3.08 % | 0.0 | 0.229 | 203.95 | 2.6e-18 | 0.335 | 0.009 |
| Statistics from the 128x128 thumbnail | 0.8726 ± 0.0030 | +0.0019 [0.0010, 0.0028] | 0.8053 | 0.9779 | 0.1534 | 0.8461 | +3.12 % | 0.3 | 2.309 | 199.01 | 1.3e-22 | 0.331 | 0.009 |

Native resolution means: UC Merced 256x256, AID 600x600, DIV2K about 2K wide (each image as stored). The 256 and 128 copies are square (cv2 INTER_AREA), like the selector's thumbnail.

