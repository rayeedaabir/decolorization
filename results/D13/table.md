# D13 -- Selection vs regression

_Written by ablate.py on 13 Dec 2026 18:08. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BT.709 (fixed) | 0.8398 ± 0.0036 | -0.0290 [-0.0326, -0.0254] | 0.7526 | 0.9950 | 0.0217 | 0.8806 | 0.0408 | 0.8845 | -0.00 % | 12.3 | 1/16 |  |  | 0.0000 | -0.671 | 0.0000 |
| Best single global weighting | 0.8448 ± 0.0033 | -0.0242 [-0.0278, -0.0206] | 0.7678 | 0.9824 | 0.0927 | 0.8806 | 0.0358 | 0.8845 | +0.60 % | 10.0 | 1/16 |  |  | 0.0000 | -0.679 | 0.0001 |
| Regression, unconstrained | 0.8483 ± 0.0089 | -0.0204 [-0.0239, -0.0169] | 0.7730 | 0.9842 | 0.1193 | 0.8806 | 0.0323 | 0.8845 | +1.02 % |  | 0/16 | 154244 | 0.781 | 0.0000 | -0.510 | 0.0127 |
| Regression, simplex-projected | 0.8478 ± 0.0062 | -0.0208 [-0.0243, -0.0175] | 0.7700 | 0.9869 | 0.1155 | 0.8806 | 0.0328 | 0.8845 | +0.95 % |  | 0/16 | 154244 | 0.780 | 0.0000 | -0.602 | 0.0127 |
| Regression, softmax-parameterised | 0.8567 ± 0.0067 | -0.0117 [-0.0148, -0.0088] | 0.7828 | 0.9851 | 0.1168 | 0.8806 | 0.0239 | 0.8845 | +2.02 % |  | 0/16 | 154244 | 0.777 | 0.0000 | -0.365 | 0.0127 |
| Exhaustive scoring of all K (quick metric) | 0.8798 ± 0.0026 | +0.0114 [0.0095, 0.0134] | 0.8114 | 0.9830 | 0.1514 | 0.8806 | 0.0008 | 0.8845 | +4.77 % | 81.3 | 16/16 |  |  | 0.0000 | 0.917 | 0.0001 |
| **Selection (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| BT.709 (fixed) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Best single global weighting | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Regression, unconstrained | 16 | 0.049 / 1.141 / 1.794 |  | 0.541 |  |  |  | 21.2 |
| Regression, simplex-projected | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.1 |
| Regression, softmax-parameterised | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.6 |
| Exhaustive scoring of all K (quick metric) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Selection (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
