# D1 -- Cue-bank composition

_Written by ablate.py on 13 Dec 2026 20:08. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RGB | 0.8744 ± 0.0033 | +0.0059 [0.0038, 0.0081] | 0.8086 | 0.9788 | 0.1387 | 0.8831 | 0.0087 | 0.8842 | +4.12 % | 40.9 | 14/16 | 155024 | 0.778 | 0.0000 | 0.502 | 0.0032 |
| **RGB + C (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| RGB + MSR | 0.8719 ± 0.0039 | +0.0036 [0.0015, 0.0059] | 0.8066 | 0.9756 | 0.1374 | 0.8831 | 0.0112 | 0.8865 | +3.83 % | 44.1 | 16/16 | 155024 | 0.779 | 0.0000 | 0.284 | 0.0412 |
| RGB + C + (1-C) | 0.8609 ± 0.0044 | -0.0078 [-0.0100, -0.0057] | 0.7863 | 0.9820 | 0.1368 | 0.8729 | 0.0120 | 0.8741 | +2.51 % | 55.2 | 14/16 | 155024 | 0.778 | 0.0000 | -0.575 | 0.0018 |
| RGB + MSR + C | 0.8657 ± 0.0040 | -0.0025 [-0.0044, -0.0005] | 0.7959 | 0.9782 | 0.1343 | 0.8785 | 0.0127 | 0.8825 | +3.09 % | 47.5 | 15/16 | 155024 | 0.777 | 0.0000 | -0.396 | 0.0250 |
| RGB + MSR + C + (1-C) | 0.8556 ± 0.0043 | -0.0136 [-0.0161, -0.0111] | 0.7792 | 0.9830 | 0.1090 | 0.8693 | 0.0137 | 0.8726 | +1.88 % | 57.5 | 12/16 | 155024 | 0.779 | 0.0000 | -0.627 | 0.0003 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| RGB | 16 | 0.135 / 1.086 / 1.924 | 0.97 | 0.006 |  |  |  | 20.8 |
| RGB + C (reference) | 16 | 0.049 / 1.141 / 1.794 | 4.50 | 0.000 |  |  |  | 21.9 |
| RGB + MSR | 16 | 0.077 / 1.125 / 1.803 | 16.22 | 0.000 |  |  |  | 21.3 |
| RGB + C + (1-C) | 16 | 0.003 / 1.249 / 1.730 | 4.60 | 0.000 |  |  |  | 20.7 |
| RGB + MSR + C | 16 | 0.026 / 1.128 / 1.701 | 20.03 | 0.000 |  |  |  | 20.8 |
| RGB + MSR + C + (1-C) | 16 | 0.014 / 1.158 / 1.625 | 20.10 | 0.000 |  |  |  | 20.8 |
