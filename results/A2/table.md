# A2 -- Interactions found in Phase A: cue bank x weight constraint x selection rule (post-hoc)

_Written by ablate.py on 14 Dec 2026 02:10. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **RGB + C, convex, learned ViT (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| RGB, convex, learned ViT | 0.8744 ± 0.0033 | +0.0059 [0.0038, 0.0081] | 0.8086 | 0.9788 | 0.1387 | 0.8831 | 0.0087 | 0.8842 | +4.12 % | 40.9 | 14/16 | 155024 | 0.778 | 0.0000 | 0.502 | 0.0016 |
| RGB + C, affine, learned ViT | 0.8905 ± 0.0025 | +0.0221 [0.0190, 0.0252] | 0.8468 | 0.9605 | 0.1513 | 0.9032 | 0.0127 | 0.9109 | +6.05 % | 38.9 | 15/16 | 155024 | 0.782 | 0.0000 | 0.646 | 0.0004 |
| RGB, affine, learned ViT | 0.8922 ± 0.0022 | +0.0239 [0.0208, 0.0271] | 0.8401 | 0.9698 | 0.1982 | 0.9024 | 0.0102 | 0.9065 | +6.25 % | 37.6 | 16/16 | 155024 | 0.782 | 0.0000 | 0.615 | 0.0001 |
| RGB + C, convex, Lu's energy (brief) | 0.8753 ± 0.0025 | +0.0068 [0.0048, 0.0089] | 0.8052 | 0.9847 | 0.1273 | 0.8806 | 0.0053 | 0.8845 | +4.23 % | 54.8 | 16/16 |  | 1.303 | 0.0000 | 0.370 | 0.0016 |
| RGB, convex, Lu's energy (brief) | 0.8790 ± 0.0027 | +0.0102 [0.0082, 0.0124] | 0.8127 | 0.9819 | 0.1206 | 0.8831 | 0.0041 | 0.8842 | +4.67 % | 49.7 | 16/16 |  | 1.132 | 0.0000 | 0.675 | 0.0001 |
| RGB + C, affine, Lu's energy (brief) | 0.8967 ± 0.0029 | +0.0281 [0.0252, 0.0310] | 0.8551 | 0.9616 | 0.1428 | 0.9032 | 0.0065 | 0.9109 | +6.79 % | 48.6 | 16/16 |  | 1.163 | 0.0000 | 0.757 | 0.0001 |
| RGB, affine, Lu's energy (brief) | 0.8959 ± 0.0026 | +0.0273 [0.0242, 0.0305] | 0.8452 | 0.9703 | 0.1752 | 0.9024 | 0.0065 | 0.9065 | +6.69 % | 46.2 | 16/16 |  | 1.147 | 0.0000 | 0.751 | 0.0001 |
| RGB + C, affine rescaled instead of clipped, learned ViT | 0.8471 ± 0.0029 | -0.0214 [-0.0265, -0.0164] | 0.8342 | 0.9103 | 0.2038 | 0.8686 | 0.0215 | 0.8927 | +0.87 % | 19.4 | 16/16 | 155024 | 0.782 | 0.0034 | -0.095 | 0.0001 |
| RGB + C, affine, MLP on colour histograms | 0.8892 ± 0.0028 | +0.0212 [0.0181, 0.0243] | 0.8446 | 0.9610 | 0.1534 | 0.9032 | 0.0141 | 0.9109 | +5.89 % | 41.1 | 16/16 | 167824 | 0.139 | 0.0000 | 0.611 | 0.0001 |
| RGB, affine, MLP on colour histograms | 0.8889 ± 0.0019 | +0.0208 [0.0173, 0.0243] | 0.8370 | 0.9686 | 0.2001 | 0.9024 | 0.0136 | 0.9065 | +5.85 % | 41.1 | 16/16 | 167824 | 0.138 | 0.0000 | 0.585 | 0.0003 |
| RGB, affine, K = 64, 224-px thumbnail, learned ViT | 0.8961 ± 0.0021 | +0.0277 [0.0245, 0.0308] | 0.8439 | 0.9722 | 0.1923 | 0.9059 | 0.0098 | 0.9065 | +6.71 % | 21.1 | 59/64 | 166592 | 1.839 | 0.0000 | 0.760 | 0.0000 |
| RGB + C, affine, K = 64, 224-px thumbnail, learned ViT | 0.8960 ± 0.0047 | +0.0273 [0.0241, 0.0306] | 0.8542 | 0.9611 | 0.1582 | 0.9096 | 0.0136 | 0.9109 | +6.70 % | 23.8 | 56/64 | 166592 | 1.841 | 0.0000 | 0.754 | 0.0004 |
| RGB, affine, K = 64, Lu's energy (brief) | 0.8986 ± 0.0023 | +0.0299 [0.0267, 0.0331] | 0.8489 | 0.9708 | 0.1776 | 0.9059 | 0.0073 | 0.9065 | +7.01 % | 24.7 | 60/64 |  | 3.076 | 0.0000 | 0.825 | 0.0000 |
| RGB + C, affine, K = 64, Lu's energy (brief) | 0.9012 ± 0.0025 | +0.0324 [0.0294, 0.0354] | 0.8608 | 0.9624 | 0.1611 | 0.9096 | 0.0084 | 0.9109 | +7.32 % | 29.4 | 47/64 |  | 3.131 | 0.0000 | 0.833 | 0.0001 |
| RGB + C, convex, ViT top 3 + Lu's energy (brief) picks | 0.8741 ± 0.0030 | +0.0054 [0.0038, 0.0072] | 0.8034 | 0.9850 | 0.1208 | 0.8806 | 0.0065 | 0.8845 | +4.09 % | 50.5 | 16/16 | 155024 | 1.467 | 0.0000 | 0.403 | 0.0002 |
| RGB, affine, ViT top 3 + Lu's energy (brief) picks | 0.8957 ± 0.0021 | +0.0274 [0.0243, 0.0305] | 0.8437 | 0.9719 | 0.1729 | 0.9024 | 0.0067 | 0.9065 | +6.67 % | 46.6 | 16/16 | 155024 | 1.446 | 0.0000 | 0.755 | 0.0001 |
| RGB + C, affine, ViT top 3 + Lu's energy (brief) picks | 0.8956 ± 0.0021 | +0.0270 [0.0242, 0.0299] | 0.8529 | 0.9623 | 0.1330 | 0.9032 | 0.0076 | 0.9109 | +6.65 % | 46.1 | 16/16 | 155024 | 1.472 | 0.0000 | 0.752 | 0.0001 |
| Reference point: Lu's 66 RGB grid + Lu's energy (brief) (D23's best) | 0.8803 ± 0.0028 | +0.0115 [0.0094, 0.0137] | 0.8150 | 0.9813 | 0.1237 | 0.8848 | 0.0046 | 0.8845 | +4.82 % | 35.2 | 59/66 |  | 3.226 | 0.0000 | 0.726 | 0.0001 |
| Cost reference: RGB + C, affine, exhaustive quick-metric scoring | 0.9025 ± 0.0027 | +0.0339 [0.0311, 0.0368] | 0.8606 | 0.9647 | 0.1589 | 0.9032 | 0.0007 | 0.9109 | +7.48 % | 82.5 | 16/16 |  |  | 0.0000 | 0.900 | 0.0000 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| RGB + C, convex, learned ViT (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| RGB, convex, learned ViT | 16 | 0.135 / 1.086 / 1.924 |  | 0.006 |  |  |  | 20.8 |
| RGB + C, affine, learned ViT | 16 | 0.184 / 1.906 / 4.298 |  | 4.643 |  |  |  | 20.9 |
| RGB, affine, learned ViT | 16 | 0.594 / 2.273 / 5.518 |  | 2.409 |  |  |  | 20.6 |
| RGB + C, convex, Lu's energy (brief) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| RGB, convex, Lu's energy (brief) | 16 | 0.135 / 1.086 / 1.924 |  | 0.002 |  |  |  |  |
| RGB + C, affine, Lu's energy (brief) | 16 | 0.184 / 1.906 / 4.298 |  | 4.035 |  |  |  |  |
| RGB, affine, Lu's energy (brief) | 16 | 0.594 / 2.273 / 5.518 |  | 2.145 |  |  |  |  |
| RGB + C, affine rescaled instead of clipped, learned ViT | 16 | 0.030 / 1.837 / 3.951 |  | 0.000 |  |  |  | 21.5 |
| RGB + C, affine, MLP on colour histograms | 16 | 0.184 / 1.906 / 4.298 |  | 4.457 |  |  |  | 3.7 |
| RGB, affine, MLP on colour histograms | 16 | 0.594 / 2.273 / 5.518 |  | 2.446 |  |  |  | 3.7 |
| RGB, affine, K = 64, 224-px thumbnail, learned ViT | 64 | 0.140 / 2.365 / 6.925 |  | 2.593 |  |  |  | 22.8 |
| RGB + C, affine, K = 64, 224-px thumbnail, learned ViT | 64 | 0.166 / 2.224 / 5.922 |  | 5.246 |  |  |  | 22.6 |
| RGB, affine, K = 64, Lu's energy (brief) | 64 | 0.140 / 2.365 / 6.925 |  | 2.229 |  |  |  |  |
| RGB + C, affine, K = 64, Lu's energy (brief) | 64 | 0.166 / 2.224 / 5.922 |  | 4.080 |  |  |  |  |
| RGB + C, convex, ViT top 3 + Lu's energy (brief) picks | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.7 |
| RGB, affine, ViT top 3 + Lu's energy (brief) picks | 16 | 0.594 / 2.273 / 5.518 |  | 2.002 |  |  |  | 20.8 |
| RGB + C, affine, ViT top 3 + Lu's energy (brief) picks | 16 | 0.184 / 1.906 / 4.298 |  | 4.095 |  |  |  | 20.7 |
| Reference point: Lu's 66 RGB grid + Lu's energy (brief) (D23's best) | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  |  |
| Cost reference: RGB + C, affine, exhaustive quick-metric scoring | 16 | 0.184 / 1.906 / 4.298 |  | 4.444 |  |  |  |  |
