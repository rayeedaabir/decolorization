# D14 -- Selector family

_Written by ablate.py on 14 Dec 2026 01:22. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **ViT (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Small CNN | 0.8612 ± 0.0042 | -0.0071 [-0.0104, -0.0040] | 0.7925 | 0.9730 | 0.1757 | 0.8806 | 0.0194 | 0.8845 | +2.56 % | 41.1 | 15/16 | 166032 | 5.237 | 0.0000 | -0.211 | 0.0092 |
| MobileNetV3-Small (pretrained) | 0.8653 ± 0.0019 | -0.0031 [-0.0055, -0.0007] | 0.7947 | 0.9798 | 0.1451 | 0.8806 | 0.0153 | 0.8845 | +3.04 % | 38.6 | 16/16 | 1534256 | 2.502 | 0.0000 | -0.183 | 0.0453 |
| ShuffleNetV2 x0.5 (pretrained) | 0.8632 ± 0.0051 | -0.0047 [-0.0072, -0.0021] | 0.7916 | 0.9803 | 0.1462 | 0.8806 | 0.0174 | 0.8845 | +2.79 % | 37.4 | 16/16 | 358192 | 3.604 | 0.0000 | -0.230 | 0.0310 |
| ResNet-18 (pretrained; large reference) | 0.8633 ± 0.0050 | -0.0048 [-0.0074, -0.0022] | 0.7919 | 0.9793 | 0.1440 | 0.8806 | 0.0173 | 0.8845 | +2.80 % | 39.1 | 16/16 | 11184720 | 12.945 | 0.0000 | -0.280 | 0.1382 |
| MLP on colour histograms | 0.8642 ± 0.0023 | -0.0040 [-0.0069, -0.0010] | 0.7968 | 0.9749 | 0.1628 | 0.8806 | 0.0164 | 0.8845 | +2.91 % | 48.5 | 15/16 | 167824 | 0.139 | 0.9752 | -0.001 | 0.1012 |
| Linear (softmax regression) on colour histograms | 0.8573 ± 0.0034 | -0.0117 [-0.0151, -0.0085] | 0.7850 | 0.9802 | 0.1485 | 0.8806 | 0.0233 | 0.8845 | +2.08 % | 38.5 | 10/16 | 8304 | 0.117 | 0.0000 | -0.347 | 0.0010 |
| kNN on colour histograms | 0.8643 ± 0.0022 | -0.0041 [-0.0069, -0.0015] | 0.7910 | 0.9839 | 0.1200 | 0.8806 | 0.0163 | 0.8845 | +2.93 % | 39.4 | 14/16 | 0 | 0.982 | 0.0001 | -0.159 | 0.0083 |
| Gradient-boosted trees | 0.8661 ± 0.0030 | -0.0020 [-0.0044, 0.0004] | 0.7956 | 0.9793 | 0.1522 | 0.8806 | 0.0145 | 0.8845 | +3.14 % | 47.3 | 16/16 | 0 | 5.852 | 0.3894 | -0.052 | 0.0647 |
| No learning: Lu et al.'s energy picks the prototype (code form) | 0.8637 ± 0.0025 | -0.0055 [-0.0078, -0.0031] | 0.7977 | 0.9757 | 0.1020 | 0.8806 | 0.0169 | 0.8845 | +2.85 % | 25.2 | 15/16 |  | 1.185 | 0.0000 | -0.376 | 0.0004 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| ViT (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Small CNN | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 27.4 |
| MobileNetV3-Small (pretrained) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 55.9 |
| ShuffleNetV2 x0.5 (pretrained) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 64.3 |
| ResNet-18 (pretrained; large reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 62.2 |
| MLP on colour histograms | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 3.7 |
| Linear (softmax regression) on colour histograms | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 2.4 |
| kNN on colour histograms | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 0.0 |
| Gradient-boosted trees | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 0.0 |
| No learning: Lu et al.'s energy picks the prototype (code form) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
