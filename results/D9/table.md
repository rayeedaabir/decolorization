# D9 -- Codebook construction method

_Written by ablate.py on 13 Dec 2026 17:37. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **k-means + BT.709 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| k-medoids + BT.709 | 0.8714 ± 0.0031 | +0.0030 [0.0008, 0.0052] | 0.8051 | 0.9762 | 0.1578 | 0.8831 | 0.0116 | 0.8845 | +3.77 % | 41.0 | 15/16 | 155024 | 0.776 | 0.0000 | 0.382 | 0.0352 |
| GMM means + BT.709 | 0.8684 ± 0.0050 | +0.0001 [-0.0020, 0.0022] | 0.8007 | 0.9775 | 0.1523 | 0.8823 | 0.0139 | 0.8845 | +3.41 % | 42.2 | 15/16 | 155024 | 0.781 | 0.0000 | 0.267 | 0.6626 |
| E-weighted greedy coverage | 0.8740 ± 0.0032 | +0.0056 [0.0034, 0.0079] | 0.8095 | 0.9757 | 0.1581 | 0.8856 | 0.0116 | 0.8845 | +4.08 % | 42.1 | 16/16 | 155024 | 0.777 | 0.0000 | 0.502 | 0.0037 |
| Uniform simplex grid, 16 points | 0.8652 ± 0.0039 | -0.0036 [-0.0061, -0.0011] | 0.7947 | 0.9805 | 0.1576 | 0.8776 | 0.0124 | 0.8845 | +3.03 % | 58.7 | 13/16 | 155024 | 0.776 | 0.0000 | -0.159 | 0.0206 |
| Lu et al. 66-point RGB grid | 0.8747 ± 0.0040 | +0.0064 [0.0043, 0.0086] | 0.8092 | 0.9784 | 0.1420 | 0.8848 | 0.0101 | 0.8845 | +4.16 % | 27.9 | 50/66 | 158274 | 0.777 | 0.0000 | 0.547 | 0.0061 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| k-means + BT.709 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| k-medoids + BT.709 | 16 | 0.000 / 1.192 / 1.894 |  | 0.000 |  |  |  | 20.9 |
| GMM means + BT.709 | 16 | 0.051 / 1.168 / 1.849 |  | 0.000 |  |  |  | 20.7 |
| E-weighted greedy coverage | 16 | 0.063 / 1.142 / 1.978 |  | 0.000 |  |  |  | 20.8 |
| Uniform simplex grid, 16 points | 16 | 0.570 / 1.049 / 2.000 |  | 0.000 |  |  |  | 20.7 |
| Lu et al. 66-point RGB grid | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  | 20.7 |
