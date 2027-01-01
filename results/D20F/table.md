# D20F -- Resolution of the chroma cue's statistics, with the selection re-run (A2's best arm)

_d20_cue_resolution.py, 14 Dec 2026 05:15; 1265 development images at native resolution (2085 image-seed rows: the held-out rows of A2, seeds [0, 1, 2, 3, 4]); A2's arm 'RGB + C, affine, K = 64, Lu's energy (brief)': Lu's energy re-selects among the seed's codebook with each chroma variant, so the changed cue reaches selection and fusion; E, CCPR, CCFR with tau 1-40 and 4000 pairs, CCPR-iso dL* <= 2, at native resolution. Chroma ms: median of 20 calls, one thread, first 8 DIV2K development images (3.0 MP on average)._

| Arm | Realized E (native) | dE vs native [95 % CI] | CCPR | CCFR | CCPR-iso | BT.709 E | Gain vs BT.709 | Axis sign flipped (% images) | Chroma px outside [0,1] before clip (%) | Chroma-cue ms (native, 1 thread) | Grey px clipped (%) | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Native resolution (reference: the deployed pipeline)** | 0.9023 ± 0.0031 | — | 0.8605 | 0.9646 | 0.1509 | 0.8461 | +6.63 % | 0.0 | 0.000 | 201.70 | 4.680 | — | — | — |
| Statistics from a 256x256 copy | 0.9023 ± 0.0027 | +0.0001 [-0.0004, 0.0006] | 0.8601 | 0.9649 | 0.1511 | 0.8461 | +6.63 % | 0.0 | 0.229 | 202.62 | 4.708 | 0.084 | -0.065 | 1.000 |
| Statistics from the 128x128 thumbnail | 0.9021 ± 0.0030 | -0.0000 [-0.0006, 0.0006] | 0.8592 | 0.9654 | 0.1515 | 0.8461 | +6.61 % | 0.3 | 2.309 | 197.38 | 4.630 | 0.002 | -0.107 | 1.000 |

Native resolution means: UC Merced 256x256, AID 600x600, DIV2K about 2K wide (each image as stored). The 256 and 128 copies are square (cv2 INTER_AREA), like the selector's thumbnail.

