# D18 -- Inference rule

_Written by ablate.py on 13 Dec 2026 19:11. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Hard arg-max (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Top-2 softmax-weighted blend | 0.8647 ± 0.0032 | -0.0042 [-0.0059, -0.0026] | 0.7946 | 0.9811 | 0.1292 | 0.8806 | 0.0159 | 0.8845 | +2.97 % | 44.7 | 16/16 | 155024 | 0.785 | 0.0000 | -0.249 | 0.0109 |
| Full softmax-weighted blend | 0.8577 ± 0.0038 | -0.0113 [-0.0133, -0.0095] | 0.7804 | 0.9883 | 0.0907 | 0.8806 | 0.0229 | 0.8845 | +2.13 % | 44.7 | 16/16 | 155024 | 0.779 | 0.0000 | -0.646 | 0.0016 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Hard arg-max (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Top-2 softmax-weighted blend | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.9 |
| Full softmax-weighted blend | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.9 |
