# D17 -- Training hyperparameters

_Written by ablate.py on 13 Dec 2026 19:05. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **lr 3e-4, 60 epochs, batch 16, no aug (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| lr 1e-4 | 0.8681 ± 0.0023 | -0.0004 [-0.0025, 0.0016] | 0.7998 | 0.9779 | 0.1455 | 0.8806 | 0.0125 | 0.8845 | +3.37 % | 42.1 | 14/16 | 155024 | 0.784 | 0.0662 | -0.106 | 0.8330 |
| lr 1e-3 | 0.8693 ± 0.0047 | +0.0008 [-0.0013, 0.0030] | 0.7997 | 0.9789 | 0.1464 | 0.8806 | 0.0113 | 0.8845 | +3.52 % | 45.9 | 16/16 | 155024 | 0.782 | 1.0000 | 0.031 | 1.0000 |
| 30 epochs | 0.8663 ± 0.0056 | -0.0020 [-0.0037, -0.0002] | 0.7966 | 0.9782 | 0.1465 | 0.8806 | 0.0143 | 0.8845 | +3.16 % | 41.1 | 16/16 | 155024 | 0.782 | 0.0015 | -0.162 | 0.8330 |
| 120 epochs | 0.8704 ± 0.0032 | +0.0015 [0.0002, 0.0030] | 0.8004 | 0.9805 | 0.1434 | 0.8806 | 0.0102 | 0.8845 | +3.64 % | 44.3 | 16/16 | 155024 | 0.784 | 1.0000 | 0.010 | 0.8330 |
| batch 8 | 0.8687 ± 0.0026 | -0.0000 [-0.0021, 0.0019] | 0.7990 | 0.9797 | 0.1430 | 0.8806 | 0.0119 | 0.8845 | +3.45 % | 45.3 | 15/16 | 155024 | 0.782 | 1.0000 | 0.030 | 1.0000 |
| batch 32 | 0.8671 ± 0.0029 | -0.0014 [-0.0034, 0.0006] | 0.8003 | 0.9756 | 0.1536 | 0.8806 | 0.0135 | 0.8845 | +3.26 % | 45.1 | 15/16 | 155024 | 0.774 | 1.0000 | -0.034 | 0.2241 |
| flip augmentation | 0.8692 ± 0.0037 | +0.0006 [-0.0015, 0.0027] | 0.8026 | 0.9757 | 0.1554 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 48.2 | 16/16 | 155024 | 0.777 | 0.1319 | 0.097 | 1.0000 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| lr 3e-4, 60 epochs, batch 16, no aug (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| lr 1e-4 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.0 |
| lr 1e-3 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.6 |
| 30 epochs | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 10.3 |
| 120 epochs | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 41.3 |
| batch 8 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 40.0 |
| batch 32 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 11.0 |
| flip augmentation | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.8 |
