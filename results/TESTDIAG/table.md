# TESTDIAG -- Clipping, a cap on clipping, and photos shared by two test sets

_test_diagnostics.py, 28 Dec 2026 05:30. Post hoc; no score of the test-set tables changes._

## Pixels clipped to 0 or 1

The deployed file (seed 0), as in the test-set tables; in brackets the lowest and highest median of the five seeds. BT.709 and Lu RT are convex and cannot clip.

| Test set | Method | Images | Clipped, median (%) [seeds] | Clipped, mean (%) | above 1 (%) | below 0 (%) | Off by half a grey level or more, median (%) | Images with > 10 % clipped (%) | Images with > 25 % clipped (%) |
|---|---|---|---|---|---|---|---|---|---|
| Color250 | Proposed (R, G, B, Chroma) | 250 | 14.1 [12.8, 14.1] | 20.2 | 13.5 | 6.7 | 13.6 | 60 | 27 |
| Color250 | RGB-only variant | 250 | 8.0 [7.8, 8.3] | 12.2 | 7.5 | 4.7 | 7.8 | 43 | 12 |
| Cadik | Proposed (R, G, B, Chroma) | 25 | 15.7 [15.1, 17.6] | 24.2 | 16.8 | 7.4 | 15.5 | 80 | 40 |
| Cadik | RGB-only variant | 25 | 9.4 [9.2, 15.0] | 15.4 | 6.5 | 8.9 | 9.4 | 44 | 20 |
| Kodak-24 | Proposed (R, G, B, Chroma) | 24 | 3.3 [2.4, 4.2] | 5.6 | 3.4 | 2.2 | 3.1 | 12 | 8 |
| Kodak-24 | RGB-only variant | 24 | 2.2 [1.5, 2.4] | 5.8 | 2.9 | 2.9 | 2.0 | 17 | 8 |

## The frozen method with at most 10 % clipped pixels (post hoc, supplement)

One change: a weighting that clips more than 10 % of the 4,096 sampled pixels may not be chosen. Same list (K = 96), same energy. The deployed file (seed 0), as in the test-set tables; test: Wilcoxon per picture (identical pictures once), Holm over all rows except the clipped share, which falls by construction. Lower is better for NIQE, BRISQUE and clipped pixels.

| Test set | Metric | Frozen method | At most 10 % clipped | Difference [95 % CI] | Difference, lowest and highest of 5 seeds | p (Holm) | r | Pictures better with the cap (%) | Other weighting chosen (%) |
|---|---|---|---|---|---|---|---|---|---|
| Color250 | E | 0.8779 | 0.8775 | -0.0004 [-0.0049, +0.0038] | -0.0020, +0.0017 | 1.000 | -0.11 | 26 | 59 |
| Color250 | CCPR | 0.8006 | 0.8000 | -0.0006 [-0.0074, +0.0056] | -0.0034, +0.0015 | 1.000 | -0.12 | 24 | 59 |
| Color250 | CCFR | 0.9836 | 0.9841 | +0.0005 [-0.0008, +0.0017] | -0.0002, +0.0009 | 0.066 | 0.27 | 39 | 59 |
| Color250 | CCPR-iso | 0.4390 | 0.4041 | -0.0349 [-0.0561, -0.0144] | -0.0349, -0.0204 | 0.014 | -0.32 | 25 | 59 |
| Color250 | NIQE | 6.93 | 6.54 | -0.39 [-0.54, -0.27] | -0.46, -0.38 | 1.7e-09 | -0.61 | 44 | 59 |
| Color250 | BRISQUE | 39.92 | 34.01 | -5.91 [-7.34, -4.62] | -6.49, -4.90 | 2.2e-17 | -0.84 | 52 | 59 |
| Color250 | Clipped pixels (%) | 20.21 | 4.94 | -15.26 [-18.17, -12.81] | -15.26, -13.99 | not tested | -1.00 | 60 | 59 |
| Cadik | E | 0.8821 | 0.8749 | -0.0072 [-0.0160, +0.0004] | -0.0107, -0.0002 | 0.945 | -0.44 | 24 | 80 |
| Cadik | CCPR | 0.8078 | 0.7977 | -0.0100 [-0.0241, +0.0033] | -0.0165, -0.0009 | 1.000 | -0.36 | 24 | 80 |
| Cadik | CCFR | 0.9795 | 0.9808 | +0.0013 [-0.0037, +0.0062] | -0.0025, +0.0014 | 1.000 | 0.33 | 52 | 80 |
| Cadik | CCPR-iso | 0.5811 | 0.5100 | -0.0710 [-0.1173, -0.0301] | -0.0755, -0.0042 | 0.023 | -0.81 | 8 | 80 |
| Cadik | NIQE | 8.24 | 7.83 | -0.42 [-0.66, -0.20] | -0.74, -0.15 | 0.066 | -0.71 | 56 | 80 |
| Cadik | BRISQUE | 27.99 | 24.01 | -3.98 [-6.70, -1.69] | -5.39, -3.98 | 0.045 | -0.75 | 64 | 80 |
| Cadik | Clipped pixels (%) | 24.24 | 4.61 | -19.62 [-28.45, -12.12] | -19.62, -15.48 | not tested | -1.00 | 80 | 80 |
| Kodak-24 | E | 0.8834 | 0.8844 | +0.0010 [-0.0017, +0.0049] | -0.0019, +0.0027 | 1.000 | 0.00 | 4 | 12 |
| Kodak-24 | CCPR | 0.8114 | 0.8132 | +0.0019 [-0.0025, +0.0082] | -0.0041, +0.0043 | 1.000 | 0.00 | 4 | 12 |
| Kodak-24 | CCFR | 0.9768 | 0.9767 | -0.0001 [-0.0003, +0.0000] | -0.0004, +0.0027 | 1.000 | -0.67 | 4 | 12 |
| Kodak-24 | CCPR-iso | 0.2898 | 0.2665 | -0.0233 [-0.0653, +0.0000] | -0.0307, +0.0127 | 1.000 | -1.00 | 0 | 12 |
| Kodak-24 | NIQE | 3.07 | 3.00 | -0.06 [-0.14, +0.00] | -0.12, -0.02 | 1.000 | -1.00 | 12 | 12 |
| Kodak-24 | BRISQUE | 11.28 | 10.75 | -0.53 [-1.37, +0.03] | -1.43, -0.53 | 1.000 | -0.67 | 8 | 12 |
| Kodak-24 | Clipped pixels (%) | 5.58 | 3.23 | -2.35 [-5.60, +0.00] | -3.36, -1.93 | not tested | -1.00 | 12 | 12 |

## The same photo in two test sets

| Set A | Picture | Size | Set B | Picture | Size | Correlation of 32 x 32 grey thumbnails |
|---|---|---|---|---|---|---|
| Cadik | girl.png | 390x260 | Kodak-24 | kodim15.png | 768x512 | 0.9999 |
| Cadik | kodim03.png | 390x260 | Kodak-24 | kodim03.png | 768x512 | 0.9999 |

Pairs above 0.98 are listed; the next highest correlation between two sets is 0.791. The sets are scored separately and never pooled, so no test counts a photo twice.
