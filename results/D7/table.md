# D7 -- Screening metric used to score prototypes

_Written by ablate.py on 13 Dec 2026 19:31. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **tau 5..40, 2500 pairs (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| tau 5..40, 10 000 pairs | 0.8696 ± 0.0038 | +0.0010 [-0.0006, 0.0027] | 0.8023 | 0.9764 | 0.1542 | 0.8806 | 0.0110 | 0.8845 | +3.56 % | 46.0 | 15/16 | 155024 | 0.777 | 0.9593 | 0.002 | 1.0000 |
| tau 1..40, 2500 pairs | 0.8683 ± 0.0025 | -0.0003 [-0.0018, 0.0012] | 0.8013 | 0.9752 | 0.1571 | 0.8806 | 0.0123 | 0.8845 | +3.40 % | 45.6 | 16/16 | 155024 | 0.777 | 0.1880 | -0.083 | 0.7629 |
| Full metric | 0.8692 ± 0.0035 | +0.0005 [-0.0013, 0.0024] | 0.8019 | 0.9762 | 0.1560 | 0.8806 | 0.0114 | 0.8845 | +3.51 % | 43.3 | 15/16 | 155024 | 0.776 | 0.6406 | -0.044 | 1.0000 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| tau 5..40, 2500 pairs (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  | 15.9 | 21.9 |
| tau 5..40, 10 000 pairs | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 | 0.986 | 83.5 | 17.2 | 20.9 |
| tau 1..40, 2500 pairs | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 | 0.990 | 88.0 | 21.6 | 21.0 |
| Full metric | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 | 1.000 | 100.0 | 24.3 | 21.0 |
