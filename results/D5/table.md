# D5 -- Weight constraint

_Written by ablate.py on 13 Dec 2026 21:31. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Simplex (convex) (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Non-negative, no sum-to-one (+ rescale) | 0.8479 ± 0.0021 | -0.0212 [-0.0265, -0.0161] | 0.8344 | 0.9106 | 0.1802 | 0.8678 | 0.0198 | 0.8897 | +0.98 % | 25.1 | 16/16 | 155024 | 0.783 | 0.2786 | -0.035 | 0.0001 |
| Affine (negative weights allowed, sum-to-one, clipped) | 0.8905 ± 0.0025 | +0.0221 [0.0190, 0.0252] | 0.8468 | 0.9605 | 0.1513 | 0.9032 | 0.0127 | 0.9109 | +6.05 % | 38.9 | 15/16 | 155024 | 0.782 | 0.0000 | 0.646 | 0.0001 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Simplex (convex) (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Non-negative, no sum-to-one (+ rescale) | 16 | 0.018 / 1.083 / 1.736 |  | 0.000 |  |  |  | 21.3 |
| Affine (negative weights allowed, sum-to-one, clipped) | 16 | 0.184 / 1.906 / 4.298 |  | 4.643 |  |  |  | 20.9 |
