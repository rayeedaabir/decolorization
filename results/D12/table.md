# D12 -- Loss

_Written by ablate.py on 13 Dec 2026 18:00. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **KL to soft targets (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Cross-entropy to hard targets | 0.8653 ± 0.0039 | -0.0032 [-0.0059, -0.0006] | 0.7944 | 0.9802 | 0.1476 | 0.8806 | 0.0153 | 0.8845 | +3.04 % | 42.3 | 16/16 | 155024 | 0.781 | 0.0000 | -0.203 | 0.0220 |
| Expected-E (maximise sum softmax * E) | 0.8438 ± 0.0032 | -0.0251 [-0.0288, -0.0214] | 0.7727 | 0.9722 | 0.1360 | 0.8806 | 0.0368 | 0.8845 | +0.48 % | 18.1 | 1/16 | 155024 | 0.784 | 0.0000 | -0.694 | 0.0000 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| KL to soft targets (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Cross-entropy to hard targets | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.7 |
| Expected-E (maximise sum softmax * E) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.8 |
