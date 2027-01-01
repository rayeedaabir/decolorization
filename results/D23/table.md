# D23 -- Candidate set x selection rule (vs Lu et al.'s real-time method)

_Written by ablate.py on 13 Dec 2026 19:14. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Our codebook (K = 16, RGB + C) + learned ViT (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Our codebook + Lu's energy (code form) | 0.8637 ± 0.0025 | -0.0055 [-0.0078, -0.0031] | 0.7977 | 0.9757 | 0.1020 | 0.8806 | 0.0169 | 0.8845 | +2.85 % | 25.2 | 15/16 |  | 1.185 | 0.0000 | -0.376 | 0.0002 |
| Our codebook + Lu's energy (brief's text) | 0.8753 ± 0.0025 | +0.0068 [0.0048, 0.0089] | 0.8052 | 0.9847 | 0.1273 | 0.8806 | 0.0053 | 0.8845 | +4.23 % | 54.8 | 16/16 |  | 1.303 | 0.0000 | 0.370 | 0.0024 |
| Lu's 66-point RGB grid + learned ViT | 0.8747 ± 0.0040 | +0.0064 [0.0043, 0.0086] | 0.8092 | 0.9784 | 0.1420 | 0.8848 | 0.0101 | 0.8845 | +4.16 % | 27.9 | 50/66 | 158274 | 0.777 | 0.0000 | 0.547 | 0.0030 |
| Lu's 66-point RGB grid + Lu's energy (code form) = Lu RT | 0.8664 ± 0.0026 | -0.0028 [-0.0053, -0.0003] | 0.8052 | 0.9711 | 0.1047 | 0.8848 | 0.0185 | 0.8845 | +3.17 % | 6.9 | 61/66 |  | 3.564 | 0.0000 | -0.144 | 0.0030 |
| Lu's 66-point RGB grid + Lu's energy (brief's text) | 0.8803 ± 0.0028 | +0.0115 [0.0094, 0.0137] | 0.8150 | 0.9813 | 0.1237 | 0.8848 | 0.0046 | 0.8845 | +4.82 % | 35.2 | 59/66 |  | 3.226 | 0.0000 | 0.726 | 0.0001 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Our codebook (K = 16, RGB + C) + learned ViT (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Our codebook + Lu's energy (code form) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Our codebook + Lu's energy (brief's text) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Lu's 66-point RGB grid + learned ViT | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  | 20.7 |
| Lu's 66-point RGB grid + Lu's energy (code form) = Lu RT | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  |  |
| Lu's 66-point RGB grid + Lu's energy (brief's text) | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  |  |
