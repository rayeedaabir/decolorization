# D4 -- Cue normalisation

_Written by ablate.py on 13 Dec 2026 21:17. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Per-image min-max (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Percentile clip (1-99 %) + rescale | 0.8725 ± 0.0042 | +0.0036 [0.0011, 0.0062] | 0.8063 | 0.9774 | 0.1663 | 0.8854 | 0.0130 | 0.8902 | +3.90 % | 43.9 | 16/16 | 155024 | 0.772 | 0.0755 | 0.059 | 0.1353 |
| Fixed global range (no per-image stretch) | 0.8710 ± 0.0033 | +0.0024 [0.0004, 0.0044] | 0.8018 | 0.9816 | 0.1306 | 0.8792 | 0.0082 | 0.8797 | +3.72 % | 43.2 | 16/16 | 155024 | 0.771 | 0.0000 | 0.211 | 0.1353 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Per-image min-max (reference) | 16 | 0.049 / 1.141 / 1.794 | 4.86 | 0.000 |  |  |  | 21.9 |
| Percentile clip (1-99 %) + rescale | 16 | 0.058 / 1.137 / 1.811 | 4.89 | 0.000 |  |  |  | 21.4 |
| Fixed global range (no per-image stretch) | 16 | 0.051 / 0.991 / 1.817 | 4.49 | 0.000 |  |  |  | 20.7 |
