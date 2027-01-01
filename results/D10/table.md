# D10 -- BT.709 prototype and prototype distinctness

_Written by ablate.py on 13 Dec 2026 17:48. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **K = 16 with BT.709 as P0 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| K = 16 without forced BT.709 | 0.8695 ± 0.0041 | +0.0012 [-0.0006, 0.0030] | 0.8005 | 0.9789 | 0.1486 | 0.8811 | 0.0116 | 0.8845 | +3.54 % | 43.2 | 15/16 | 155024 | 0.781 | 0.9757 | -0.001 | 0.8567 |
| K = 15: prototype nearest BT.709 removed | 0.8680 ± 0.0046 | -0.0004 [-0.0024, 0.0016] | 0.8001 | 0.9772 | 0.1536 | 0.8805 | 0.0126 | 0.8845 | +3.36 % | 46.8 | 14/15 | 154959 | 0.779 | 0.4058 | -0.054 | 0.8567 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| K = 16 with BT.709 as P0 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| K = 16 without forced BT.709 | 16 | 0.288 / 1.191 / 1.813 |  | 0.000 |  |  |  | 21.3 |
| K = 15: prototype nearest BT.709 removed | 15 | 0.274 / 1.156 / 1.794 |  | 0.000 |  |  |  | 21.6 |
