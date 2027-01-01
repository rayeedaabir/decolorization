# A3 -- Checks on A2's best arm before the freeze: codebook size, energy on the shown (clipped) grey, clipping cap (post-hoc)

_Written by ablate.py on 14 Dec 2026 05:07. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **RGB + C, affine, K = 64, Lu's energy (A2's best) (reference)** | 0.9012 ± 0.0025 | — | 0.8608 | 0.9624 | 0.1611 | 0.9096 | 0.0084 | 0.9109 | +7.32 % | 29.4 | 47/64 |  | 3.131 | — | — | — |
| K = 16 | 0.8967 ± 0.0029 | -0.0043 [-0.0053, -0.0033] | 0.8551 | 0.9616 | 0.1428 | 0.9032 | 0.0065 | 0.9109 | +6.79 % | 48.6 | 16/16 |  | 1.163 | 0.0000 | -0.349 | 0.0037 |
| K = 32 | 0.8991 ± 0.0032 | -0.0020 [-0.0028, -0.0011] | 0.8577 | 0.9624 | 0.1540 | 0.9070 | 0.0079 | 0.9109 | +7.06 % | 38.8 | 30/32 |  | 1.893 | 0.0000 | -0.184 | 0.0249 |
| K = 48 | 0.9002 ± 0.0024 | -0.0007 [-0.0014, -0.0001] | 0.8598 | 0.9618 | 0.1579 | 0.9086 | 0.0084 | 0.9109 | +7.19 % | 32.2 | 40/48 |  | 2.580 | 0.0001 | -0.134 | 0.0249 |
| K = 96 | 0.9024 ± 0.0025 | +0.0015 [0.0008, 0.0022] | 0.8611 | 0.9640 | 0.1644 | 0.9107 | 0.0083 | 0.9109 | +7.46 % | 26.2 | 70/96 |  | 4.363 | 0.0000 | 0.143 | 0.0002 |
| Energy on the clipped grey (what is shown) | 0.9023 ± 0.0026 | +0.0011 [0.0007, 0.0016] | 0.8627 | 0.9621 | 0.1611 | 0.9096 | 0.0073 | 0.9109 | +7.45 % | 31.5 | 47/64 |  | 6.325 | 0.0000 | 0.579 | 0.0121 |
| Energy on the clipped grey, clipping cap 10 % | 0.9008 ± 0.0027 | -0.0002 [-0.0007, 0.0002] | 0.8604 | 0.9624 | 0.1516 | 0.9096 | 0.0088 | 0.9109 | +7.27 % | 28.1 | 49/64 |  | 6.762 | 0.0651 | -0.129 | 0.0533 |
| Energy on the clipped grey, clipping cap 5 % | 0.8989 ± 0.0027 | -0.0023 [-0.0030, -0.0017] | 0.8567 | 0.9636 | 0.1476 | 0.9096 | 0.0107 | 0.9109 | +7.04 % | 25.5 | 44/64 |  | 6.789 | 0.0000 | -0.576 | 0.0013 |
| Energy on the clipped grey, clipping cap 2 % | 0.8955 ± 0.0027 | -0.0057 [-0.0067, -0.0048] | 0.8505 | 0.9653 | 0.1394 | 0.9096 | 0.0141 | 0.9109 | +6.64 % | 22.4 | 42/64 |  | 6.805 | 0.0000 | -0.804 | 0.0001 |
| RGB only (A2's twin) | 0.8986 ± 0.0023 | -0.0025 [-0.0037, -0.0013] | 0.8489 | 0.9708 | 0.1776 | 0.9059 | 0.0073 | 0.9065 | +7.01 % | 24.7 | 60/64 |  | 3.076 | 0.0000 | -0.270 | 0.0121 |
| RGB only, energy on the clipped grey | 0.8996 ± 0.0023 | -0.0014 [-0.0025, -0.0003] | 0.8504 | 0.9710 | 0.1763 | 0.9059 | 0.0062 | 0.9065 | +7.13 % | 25.8 | 57/64 |  | 6.218 | 0.0000 | -0.227 | 0.0121 |
| Reference point: Lu's 66 RGB grid + Lu's energy (brief) | 0.8803 ± 0.0028 | -0.0209 [-0.0232, -0.0187] | 0.8150 | 0.9813 | 0.1237 | 0.8848 | 0.0046 | 0.8845 | +4.82 % | 35.2 | 59/66 |  | 3.226 | 0.0000 | -0.709 | 0.0001 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| RGB + C, affine, K = 64, Lu's energy (A2's best) (reference) | 64 | 0.166 / 2.224 / 5.922 |  | 4.080 |  |  |  |  |
| K = 16 | 16 | 0.184 / 1.906 / 4.298 |  | 4.035 |  |  |  |  |
| K = 32 | 32 | 0.155 / 2.013 / 4.920 |  | 4.024 |  |  |  |  |
| K = 48 | 48 | 0.115 / 2.208 / 5.809 |  | 4.110 |  |  |  |  |
| K = 96 | 96 | 0.124 / 2.198 / 6.627 |  | 4.097 |  |  |  |  |
| Energy on the clipped grey (what is shown) | 64 | 0.166 / 2.224 / 5.922 |  | 3.988 |  |  |  |  |
| Energy on the clipped grey, clipping cap 10 % | 64 | 0.166 / 2.224 / 5.922 |  | 1.859 |  |  |  |  |
| Energy on the clipped grey, clipping cap 5 % | 64 | 0.166 / 2.224 / 5.922 |  | 1.078 |  |  |  |  |
| Energy on the clipped grey, clipping cap 2 % | 64 | 0.166 / 2.224 / 5.922 |  | 0.487 |  |  |  |  |
| RGB only (A2's twin) | 64 | 0.140 / 2.365 / 6.925 |  | 2.229 |  |  |  |  |
| RGB only, energy on the clipped grey | 64 | 0.140 / 2.365 / 6.925 |  | 1.880 |  |  |  |  |
| Reference point: Lu's 66 RGB grid + Lu's energy (brief) | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  |  |
