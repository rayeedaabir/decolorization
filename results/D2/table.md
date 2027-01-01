# D2 -- Definition of the chroma axis

_Written by ablate.py on 13 Dec 2026 20:43. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Leading eigenvector of (a*, b*) (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Fixed a* | 0.8694 ± 0.0034 | +0.0009 [-0.0011, 0.0029] | 0.8007 | 0.9799 | 0.1345 | 0.8788 | 0.0094 | 0.8797 | +3.54 % | 42.4 | 15/16 | 155024 | 0.776 | 0.2240 | 0.052 | 0.5752 |
| Fixed b* | 0.8672 ± 0.0040 | -0.0010 [-0.0032, 0.0012] | 0.7987 | 0.9779 | 0.1497 | 0.8808 | 0.0136 | 0.8842 | +3.27 % | 42.8 | 16/16 | 155024 | 0.779 | 0.2240 | -0.049 | 0.1699 |
| Chroma magnitude sqrt(a*^2 + b*^2) | 0.8705 ± 0.0045 | +0.0018 [-0.0004, 0.0039] | 0.8019 | 0.9790 | 0.1487 | 0.8809 | 0.0104 | 0.8837 | +3.66 % | 47.2 | 15/16 | 155024 | 0.777 | 0.0116 | 0.095 | 0.4926 |
| RGB-PCA 2nd component | 0.8707 ± 0.0029 | +0.0020 [0.0000, 0.0040] | 0.8007 | 0.9827 | 0.1254 | 0.8789 | 0.0081 | 0.8798 | +3.69 % | 44.7 | 15/16 | 155024 | 0.775 | 0.0000 | 0.167 | 0.0073 |
| YCbCr Cb / Cr (two cues) | 0.8627 ± 0.0036 | -0.0058 [-0.0078, -0.0038] | 0.7884 | 0.9842 | 0.1176 | 0.8721 | 0.0094 | 0.8700 | +2.73 % | 54.7 | 15/16 | 155024 | 0.784 | 0.0000 | -0.522 | 0.0008 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Leading eigenvector of (a*, b*) (reference) | 16 | 0.049 / 1.141 / 1.794 | 5.05 | 0.000 |  |  |  | 21.9 |
| Fixed a* | 16 | 0.051 / 1.071 / 1.812 | 4.37 | 0.000 |  |  |  | 21.0 |
| Fixed b* | 16 | 0.044 / 1.138 / 1.831 | 4.36 | 0.000 |  |  |  | 21.0 |
| Chroma magnitude sqrt(a*^2 + b*^2) | 16 | 0.043 / 1.187 / 1.854 | 4.47 | 0.000 |  |  |  | 21.1 |
| RGB-PCA 2nd component | 16 | 0.054 / 1.094 / 1.820 | 3.25 | 0.000 |  |  |  | 21.0 |
| YCbCr Cb / Cr (two cues) | 16 | 0.005 / 1.258 / 1.788 | 2.13 | 0.000 |  |  |  | 20.9 |
