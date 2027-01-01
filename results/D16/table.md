# D16 -- Thumbnail resolution

_Written by ablate.py on 13 Dec 2026 18:51. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 px | 0.8653 ± 0.0024 | -0.0034 [-0.0059, -0.0010] | 0.7959 | 0.9785 | 0.1482 | 0.8806 | 0.0153 | 0.8845 | +3.04 % | 39.1 | 16/16 | 151952 | 0.488 | 0.0000 | -0.245 | 0.0119 |
| 96 px | 0.8666 ± 0.0035 | -0.0014 [-0.0035, 0.0008] | 0.7973 | 0.9783 | 0.1491 | 0.8806 | 0.0140 | 0.8845 | +3.20 % | 43.3 | 16/16 | 153232 | 0.605 | 0.0224 | -0.105 | 0.0608 |
| **128 px (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| 160 px | 0.8697 ± 0.0031 | +0.0007 [-0.0014, 0.0029] | 0.8018 | 0.9781 | 0.1477 | 0.8806 | 0.0109 | 0.8845 | +3.57 % | 46.5 | 16/16 | 157328 | 1.030 | 0.0224 | 0.114 | 0.4015 |
| 224 px | 0.8708 ± 0.0029 | +0.0022 [0.0001, 0.0041] | 0.8024 | 0.9789 | 0.1465 | 0.8806 | 0.0098 | 0.8845 | +3.70 % | 50.9 | 16/16 | 163472 | 1.836 | 0.0000 | 0.206 | 0.0608 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| 64 px | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.3 |
| 96 px | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.4 |
| 128 px (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| 160 px | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.3 |
| 224 px | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 22.7 |
