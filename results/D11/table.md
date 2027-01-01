# D11 -- Target distribution

_Written by ablate.py on 13 Dec 2026 17:56. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Soft, T = 0.005 | 0.8672 ± 0.0034 | -0.0011 [-0.0031, 0.0009] | 0.7971 | 0.9798 | 0.1498 | 0.8806 | 0.0134 | 0.8845 | +3.27 % | 45.8 | 16/16 | 155024 | 0.780 | 0.1501 | -0.076 | 0.3669 |
| Soft, T = 0.01 | 0.8683 ± 0.0026 | -0.0002 [-0.0019, 0.0014] | 0.7992 | 0.9792 | 0.1488 | 0.8806 | 0.0123 | 0.8845 | +3.40 % | 46.4 | 15/16 | 155024 | 0.779 | 0.7293 | 0.015 | 0.4728 |
| **Soft, T = 0.02 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Soft, T = 0.05 | 0.8679 ± 0.0024 | -0.0002 [-0.0022, 0.0018] | 0.7999 | 0.9773 | 0.1543 | 0.8806 | 0.0127 | 0.8845 | +3.36 % | 41.4 | 16/16 | 155024 | 0.782 | 0.0006 | -0.160 | 0.4728 |
| Soft, T = 0.1 | 0.8678 ± 0.0031 | +0.0001 [-0.0017, 0.0020] | 0.7992 | 0.9768 | 0.1448 | 0.8806 | 0.0128 | 0.8845 | +3.34 % | 39.1 | 16/16 | 155024 | 0.779 | 0.0001 | -0.171 | 0.4728 |
| Hard (one-hot arg-max) | 0.8653 ± 0.0039 | -0.0032 [-0.0059, -0.0006] | 0.7944 | 0.9802 | 0.1476 | 0.8806 | 0.0153 | 0.8845 | +3.04 % | 42.3 | 16/16 | 155024 | 0.789 | 0.0000 | -0.203 | 0.1100 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Soft, T = 0.005 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.3 |
| Soft, T = 0.01 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.1 |
| Soft, T = 0.02 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Soft, T = 0.05 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.0 |
| Soft, T = 0.1 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.6 |
| Hard (one-hot arg-max) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.3 |
