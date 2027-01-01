# D3 -- Colour space for the chroma cue

_Written by ablate.py on 13 Dec 2026 21:03. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **CIELAB (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Oklab | 0.8689 ± 0.0034 | -0.0000 [-0.0023, 0.0021] | 0.7988 | 0.9813 | 0.1405 | 0.8809 | 0.0120 | 0.8837 | +3.46 % | 43.3 | 16/16 | 155024 | 0.778 | 0.0237 | 0.082 | 0.7186 |
| CIELUV | 0.8697 ± 0.0031 | +0.0009 [-0.0014, 0.0031] | 0.8011 | 0.9783 | 0.1461 | 0.8817 | 0.0119 | 0.8850 | +3.57 % | 45.8 | 15/16 | 155024 | 0.775 | 0.0171 | 0.091 | 0.5623 |
| YCbCr (linear, cheap) | 0.8682 ± 0.0031 | +0.0001 [-0.0023, 0.0024] | 0.8002 | 0.9784 | 0.1434 | 0.8797 | 0.0116 | 0.8828 | +3.38 % | 42.0 | 15/16 | 155024 | 0.778 | 0.2082 | -0.041 | 0.6418 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| CIELAB (reference) | 16 | 0.049 / 1.141 / 1.794 | 5.03 | 0.000 |  |  |  | 21.9 |
| Oklab | 16 | 0.040 / 1.165 / 1.799 | 7.19 | 0.000 |  |  |  | 21.0 |
| CIELUV | 16 | 0.056 / 1.114 / 1.774 | 5.75 | 0.000 |  |  |  | 21.0 |
| YCbCr (linear, cheap) | 16 | 0.041 / 1.074 / 1.772 | 1.64 | 0.000 |  |  |  | 20.8 |
