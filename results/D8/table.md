# D8 -- Codebook size K

_Written by ablate.py on 13 Dec 2026 16:56. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K = 4 | 0.8616 ± 0.0039 | -0.0072 [-0.0094, -0.0050] | 0.7863 | 0.9864 | 0.0927 | 0.8666 | 0.0050 | 0.8845 | +2.60 % | 72.5 | 4/4 | 154244 | 0.777 | 0.0000 | -0.525 | 0.0125 |
| K = 8 | 0.8666 ± 0.0031 | -0.0025 [-0.0047, -0.0004] | 0.7969 | 0.9799 | 0.1345 | 0.8762 | 0.0096 | 0.8845 | +3.19 % | 58.7 | 8/8 | 154504 | 0.779 | 0.0000 | -0.347 | 0.0477 |
| K = 12 | 0.8668 ± 0.0044 | -0.0010 [-0.0030, 0.0010] | 0.7966 | 0.9800 | 0.1425 | 0.8792 | 0.0124 | 0.8845 | +3.22 % | 50.1 | 12/12 | 154764 | 0.775 | 0.0000 | -0.256 | 0.2314 |
| **K = 16 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| K = 24 | 0.8701 ± 0.0037 | +0.0014 [-0.0009, 0.0036] | 0.8028 | 0.9777 | 0.1509 | 0.8827 | 0.0125 | 0.8845 | +3.62 % | 37.6 | 22/24 | 155544 | 0.779 | 0.0000 | 0.208 | 1.0000 |
| K = 32 | 0.8695 ± 0.0034 | +0.0003 [-0.0019, 0.0024] | 0.8018 | 0.9782 | 0.1519 | 0.8836 | 0.0141 | 0.8845 | +3.54 % | 32.0 | 27/32 | 156064 | 0.779 | 0.0000 | 0.274 | 1.0000 |
| K = 64 | 0.8706 ± 0.0046 | +0.0021 [0.0001, 0.0041] | 0.8033 | 0.9786 | 0.1579 | 0.8851 | 0.0144 | 0.8845 | +3.68 % | 21.9 | 44/64 | 158144 | 0.779 | 0.0000 | 0.339 | 1.0000 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| K = 4 | 4 | 0.069 / 1.217 / 1.364 |  | 0.000 |  |  |  | 22.0 |
| K = 8 | 8 | 0.135 / 1.338 / 1.631 |  | 0.000 |  |  |  | 20.4 |
| K = 12 | 12 | 0.057 / 1.242 / 1.772 |  | 0.000 |  |  |  | 20.4 |
| K = 16 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| K = 24 | 24 | 0.044 / 1.162 / 1.827 |  | 0.000 |  |  |  | 20.6 |
| K = 32 | 32 | 0.047 / 1.186 / 1.883 |  | 0.000 |  |  |  | 20.7 |
| K = 64 | 64 | 0.008 / 1.083 / 1.908 |  | 0.000 |  |  |  | 20.5 |
