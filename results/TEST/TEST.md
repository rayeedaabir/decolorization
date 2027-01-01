# Test sets -- frozen model 9ca29e074b74 (frozen 2026-12-14 06:16)

## Test sets -- Color250 (250 images, native resolution)

| Method | Source | E | CCPR | CCFR | CCPR-iso | p (Holm) E vs proposed | r | p (Holm) CCPR-iso | p (Holm) CCFR | NIQE | BRISQUE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Proposed (frozen)** | run | 0.8779 ± 0.0014 | 0.8006 | 0.9836 | 0.4390 | — | — | — | — | 6.927 | 39.918 |
| Proposed, RGB only (frozen) | run | 0.8679 | 0.7909 | 0.9778 | 0.3991 | 0.396 | -0.062 | 0.156 | 0.063 | 6.883 | 39.221 |
| GPEP/COPD 2026 | official code | 0.8628 | 0.7819 | 0.9826 | 0.2573 | 2.0e-07 | -0.392 | 2.1e-32 | 5.5e-06 | 6.576 | 33.131 |
| Lu RT (brief text) | run | 0.8459 | 0.7514 | 0.9906 | 0.2959 | 6.2e-19 | -0.663 | 3.7e-22 | 1.7e-10 | 6.429 | 33.340 |
| Lu 2014 | released | 0.8317 | 0.7322 | 0.9972 | 0.2043 | 7.9e-25 | -0.768 | 8.0e-35 | 5.0e-31 | 6.403 | 33.123 |
| Lu RT (code) | run | 0.8292 | 0.7292 | 0.9944 | 0.2019 | 1.9e-24 | -0.760 | 1.2e-33 | 1.0e-19 | 6.476 | 32.958 |
| DeColorful-Net (expert A) | official code | 0.8174 | 0.7622 | 0.8998 | 0.2225 | 5.1e-35 | -0.923 | 1.5e-16 | 6.7e-41 | 5.814 | 33.830 |
| Lu 2012 | released | 0.8090 | 0.7052 | 0.9975 | 0.1727 | 7.1e-31 | -0.861 | 7.0e-36 | 2.3e-32 | 6.456 | 33.841 |
| cv2decolor | run | 0.8068 | 0.7031 | 0.9968 | 0.1799 | 1.3e-31 | -0.872 | 3.5e-35 | 1.5e-31 | 6.442 | 33.838 |
| Grundland 2007 | released | 0.8038 | 0.6981 | 0.9906 | 0.2823 | 2.0e-33 | -0.899 | 5.5e-13 | 4.2e-12 | 6.410 | 33.388 |
| BT.709 + stretch | run | 0.7956 | 0.6906 | 0.9943 | 0.0408 | 1.3e-32 | -0.887 | 1.2e-40 | 2.3e-20 | 6.584 | 33.425 |
| CIE Y | released | 0.7936 | 0.6886 | 0.9999 | 0.0134 | 1.7e-34 | -0.915 | 9.8e-41 | 4.9e-40 | 6.561 | 33.864 |
| Smith 2008 | released | 0.7904 | 0.6852 | 0.9989 | 0.0164 | 7.1e-36 | -0.935 | 9.8e-41 | 1.5e-37 | 6.667 | 34.776 |
| BT.709 | run | 0.7828 | 0.6741 | 0.9978 | 0.0384 | 1.0e-34 | -0.918 | 1.2e-40 | 2.1e-32 | 6.586 | 33.563 |
| DeColorful-Net (expert B) | official code | 0.7827 | 0.7094 | 0.9206 | 0.1680 | 2.0e-39 | -0.981 | 6.5e-24 | 1.1e-34 | 5.743 | 29.154 |
| Gooch 2005 | released | 0.7786 | 0.6693 | 0.9954 | 0.0903 | 1.5e-35 | -0.930 | 7.2e-39 | 7.5e-23 | 6.612 | 32.256 |
| DeColorful-Net (expert C) | official code | 0.7577 | 0.6851 | 0.8945 | 0.1853 | 2.2e-39 | -0.981 | 1.2e-20 | 6.7e-41 | 6.396 | 38.584 |

Friedman on E (246 images, 17 methods): chi2 = 1530.89, p = < 1e-300; Nemenyi CD (alpha 0.05) = 1.575. Average ranks: Proposed (frozen) 3.35, Proposed, RGB only (frozen) 3.51, GPEP/COPD 2026 4.09, Lu RT (brief text) 6.07, Lu 2014 7.57, Lu RT (code) 8.27, DeColorful-Net (expert A) 8.72, Lu 2012 9.74, Smith 2008 9.88, cv2decolor 10.00, CIE Y 10.24, BT.709 + stretch 10.41, Grundland 2007 10.84, DeColorful-Net (expert B) 12.29, BT.709 12.29, DeColorful-Net (expert C) 12.40, Gooch 2005 13.33. Figure: cd_Color250.png

Note: means are over all 250 images; every statistical test (Wilcoxon + Holm, r, Friedman, Nemenyi ranks, E1's p) uses the 246 distinct images, because 4 image(s) are pixel-identical to another image of the set (217 = 202, 226 = 207, 220 = 208, 215 = 209) and count once.

## Test sets -- Cadik (25 images, native resolution)

| Method | Source | E | CCPR | CCFR | CCPR-iso | p (Holm) E vs proposed | r | p (Holm) CCPR-iso | p (Holm) CCFR | NIQE | BRISQUE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Proposed (frozen)** | run | 0.8821 ± 0.0049 | 0.8078 | 0.9795 | 0.5811 | — | — | — | — | 8.243 | 27.989 |
| Proposed, RGB only (frozen) | run | 0.8740 | 0.8030 | 0.9717 | 0.5248 | 0.381 | -0.206 | 0.560 | 1.000 | 8.166 | 26.843 |
| GPEP/COPD 2026 | official code | 0.8517 | 0.7813 | 0.9707 | 0.3981 | 0.001 | -0.735 | 5.7e-04 | 1.000 | 7.757 | 23.213 |
| Lu RT (brief text) | run | 0.8340 | 0.7401 | 0.9873 | 0.3578 | 2.2e-04 | -0.846 | 3.2e-04 | 0.309 | 7.871 | 24.647 |
| Lu RT (code) | run | 0.8129 | 0.7125 | 0.9910 | 0.2825 | 1.8e-05 | -0.938 | 2.8e-05 | 0.049 | 8.008 | 24.558 |
| cv2decolor | run | 0.8079 | 0.7086 | 0.9884 | 0.3495 | 2.5e-05 | -0.926 | 5.9e-05 | 0.004 | 7.734 | 24.771 |
| Rasche 2005 | released | 0.7995 | 0.7054 | 0.9634 | 0.2750 | 2.2e-04 | -0.834 | 3.9e-06 | 1.000 | 7.841 | 24.191 |
| BT.709 + stretch | run | 0.7751 | 0.6768 | 0.9594 | 0.1049 | 8.3e-06 | -0.963 | 1.0e-06 | 1.000 | 7.535 | 22.361 |
| Grundland 2007 | released | 0.7742 | 0.6772 | 0.9891 | 0.3030 | 3.3e-05 | -0.914 | 4.4e-04 | 0.179 | 8.127 | 25.316 |
| Neumann 2007 | released | 0.7388 | 0.6460 | 0.9329 | 0.3169 | 1.0e-06 | -1.000 | 4.9e-04 | 0.041 | 6.693 | 18.826 |
| DeColorful-Net (expert A) | official code | 0.7369 | 0.6722 | 0.8813 | 0.2079 | 8.3e-06 | -0.963 | 2.6e-04 | 1.9e-06 | 6.668 | 25.485 |
| Gooch 2005 | released | 0.7237 | 0.6218 | 0.9928 | 0.1276 | 4.2e-06 | -0.982 | 5.0e-06 | 0.025 | 8.318 | 26.133 |
| BT.709 | run | 0.6837 | 0.5888 | 0.9968 | 0.0510 | 8.3e-06 | -0.963 | 1.0e-06 | 0.002 | 8.219 | 26.854 |
| DeColorful-Net (expert B) | official code | 0.6829 | 0.6072 | 0.8930 | 0.1551 | 1.0e-06 | -1.000 | 2.6e-04 | 1.5e-04 | 6.686 | 24.198 |
| Bala 2004 | released | 0.6778 | 0.5807 | 0.9644 | 0.1138 | 4.2e-06 | -0.982 | 4.2e-05 | 1.000 | 22.950 | 82.426 |
| Smith 2008 | released | 0.6750 | 0.5809 | 0.9956 | 0.0477 | 5.0e-06 | -0.975 | 1.0e-06 | 0.003 | 7.192 | 24.395 |
| DeColorful-Net (expert C) | official code | 0.6604 | 0.5845 | 0.8594 | 0.1719 | 1.0e-06 | -1.000 | 4.4e-04 | 1.0e-06 | 7.344 | 31.702 |
| CIE Y | released | 0.6556 | 0.5627 | 0.9966 | 0.0122 | 5.0e-06 | -0.975 | 1.0e-06 | 0.003 | 8.310 | 28.463 |

Friedman on E (25 images, 18 methods): chi2 = 198.35, p = 6.1e-33; Nemenyi CD (alpha 0.05) = 5.268. Average ranks: Proposed (frozen) 2.76, Proposed, RGB only (frozen) 3.60, GPEP/COPD 2026 5.40, Lu RT (brief text) 5.70, Rasche 2005 7.16, Lu RT (code) 7.26, Grundland 2007 8.08, BT.709 + stretch 8.98, DeColorful-Net (expert A) 9.32, cv2decolor 9.36, BT.709 11.26, Gooch 2005 11.88, Smith 2008 12.48, Bala 2004 12.96, DeColorful-Net (expert B) 13.08, Neumann 2007 13.12, DeColorful-Net (expert C) 14.08, CIE Y 14.52. Figure: cd_Cadik.png

## Test sets -- Kodak-24 (24 images, native resolution)

| Method | Source | E | CCPR | CCFR | CCPR-iso | p (Holm) E vs proposed | r | p (Holm) CCPR-iso | p (Holm) CCFR | NIQE | BRISQUE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Proposed (frozen)** | run | 0.8834 ± 0.0018 | 0.8114 | 0.9768 | 0.2898 | — | — | — | — | 3.066 | 11.282 |
| Proposed, RGB only (frozen) | run | 0.8740 | 0.8026 | 0.9727 | 0.2768 | 0.264 | -0.267 | 0.690 | 0.855 | 3.070 | 11.020 |
| GPEP/COPD 2026 | official code | 0.8621 | 0.8128 | 0.9406 | 0.1074 | 0.017 | -0.600 | 1.8e-05 | 0.190 | 2.981 | 10.019 |
| Lu RT (brief text) | run | 0.8350 | 0.7354 | 0.9920 | 0.1087 | 1.2e-05 | -0.940 | 2.4e-05 | 0.003 | 2.977 | 7.993 |
| Lu RT (code) | run | 0.8238 | 0.7213 | 0.9951 | 0.0740 | 8.3e-06 | -0.960 | 1.5e-04 | 9.9e-05 | 3.006 | 7.954 |
| DeColorful-Net (expert A) | official code | 0.8148 | 0.7927 | 0.8532 | 0.2022 | 1.9e-06 | -0.993 | 0.690 | 1.2e-06 | 3.059 | 20.571 |
| BT.709 + stretch | run | 0.7999 | 0.6922 | 0.9980 | 0.0230 | 4.2e-06 | -0.980 | 1.2e-06 | 2.5e-06 | 3.020 | 8.106 |
| BT.709 | run | 0.7988 | 0.6904 | 0.9982 | 0.0229 | 4.2e-06 | -0.980 | 1.2e-06 | 2.5e-06 | 3.023 | 8.094 |
| DeColorful-Net (expert B) | official code | 0.7934 | 0.7170 | 0.9194 | 0.1357 | 1.2e-06 | -1.000 | 0.183 | 2.0e-05 | 3.034 | 17.273 |
| DeColorful-Net (expert C) | official code | 0.7849 | 0.7426 | 0.8490 | 0.1756 | 1.2e-06 | -1.000 | 0.285 | 1.2e-06 | 3.205 | 22.356 |
| cv2decolor | run | 0.7790 | 0.6683 | 0.9997 | 0.0742 | 8.3e-06 | -0.960 | 1.8e-05 | 1.2e-06 | 2.998 | 7.767 |

Friedman on E (24 images, 11 methods): chi2 = 140.72, p = 3.0e-25; Nemenyi CD (alpha 0.05) = 3.082. Average ranks: Proposed (frozen) 2.08, Proposed, RGB only (frozen) 2.50, GPEP/COPD 2026 2.75, Lu RT (brief text) 5.10, Lu RT (code) 5.69, DeColorful-Net (expert A) 7.04, cv2decolor 7.71, BT.709 + stretch 7.85, BT.709 8.19, DeColorful-Net (expert B) 8.50, DeColorful-Net (expert C) 8.58. Figure: cd_Kodak-24.png

## E1 -- E-score threshold range

| Set | tau range | Rank of proposed (of N) | E (proposed) | Best other row | E (best other row) | p (Holm) | Best method of other authors | E | p (Holm) |
|---|---|---|---|---|---|---|---|---|---|
| Color250 | {1..15} | 2 / 17 | 0.9197 | GPEP/COPD 2026 | 0.9237 | 1.000 | GPEP/COPD 2026 | 0.9237 | 0.886 |
| Color250 | {1..40} (reference) | 1 / 17 | 0.8779 | Proposed, RGB only (frozen) | 0.8679 | 1.000 | GPEP/COPD 2026 | 0.8628 | 8.1e-07 |
| Color250 | {5..40} | 1 / 17 | 0.8699 | Proposed, RGB only (frozen) | 0.8591 | 1.000 | GPEP/COPD 2026 | 0.8518 | 4.5e-08 |
| Cadik | {1..15} | 1 / 18 | 0.9293 | GPEP/COPD 2026 | 0.9281 | 1.000 | GPEP/COPD 2026 | 0.9281 | 1.000 |
| Cadik | {1..40} (reference) | 1 / 18 | 0.8821 | Proposed, RGB only (frozen) | 0.8740 | 1.000 | GPEP/COPD 2026 | 0.8517 | 0.004 |
| Cadik | {5..40} | 1 / 18 | 0.8740 | Proposed, RGB only (frozen) | 0.8649 | 1.000 | GPEP/COPD 2026 | 0.8388 | 0.003 |
| Kodak-24 | {1..15} | 1 / 11 | 0.9223 | GPEP/COPD 2026 | 0.9202 | 1.000 | GPEP/COPD 2026 | 0.9202 | 1.000 |
| Kodak-24 | {1..40} (reference) | 1 / 11 | 0.8834 | Proposed, RGB only (frozen) | 0.8740 | 1.000 | GPEP/COPD 2026 | 0.8621 | 0.040 |
| Kodak-24 | {5..40} | 1 / 11 | 0.8750 | Proposed, RGB only (frozen) | 0.8647 | 1.000 | GPEP/COPD 2026 | 0.8510 | 0.040 |

## E2 -- CCPR-iso definition sensitivity

| Set | Definition | CCPR-iso (proposed) | Best other row | CCPR-iso (best other row) | Best method of other authors | CCPR-iso | Rank of proposed | Kendall tau vs reference ranking |
|---|---|---|---|---|---|---|---|---|
| Color250 | dL* <= 0.5 | 0.4346 | Proposed, RGB only (frozen) | 0.3973 | Lu RT (brief text) | 0.2877 | 1 | 0.985 |
| Color250 | dL* <= 1 | 0.4339 | Proposed, RGB only (frozen) | 0.3979 | Lu RT (brief text) | 0.2902 | 1 | 0.985 |
| Color250 | dL* <= 2 (reference) | 0.4390 | Proposed, RGB only (frozen) | 0.3991 | Lu RT (brief text) | 0.2959 | 1 | 1.000 |
| Color250 | dL* <= 3 | 0.4420 | Proposed, RGB only (frozen) | 0.4044 | Lu RT (brief text) | 0.3020 | 1 | 0.985 |
| Color250 | dL* <= 5 | 0.4562 | Proposed, RGB only (frozen) | 0.4200 | Lu RT (brief text) | 0.3208 | 1 | 0.956 |
| Color250 | d(BT.709 luma) <= 2 | 0.4447 | Proposed, RGB only (frozen) | 0.4061 | Lu RT (brief text) | 0.3027 | 1 | 0.941 |
| Cadik | dL* <= 0.5 | 0.5787 | Proposed, RGB only (frozen) | 0.5202 | GPEP/COPD 2026 | 0.3924 | 1 | 1.000 |
| Cadik | dL* <= 1 | 0.5792 | Proposed, RGB only (frozen) | 0.5220 | GPEP/COPD 2026 | 0.3934 | 1 | 1.000 |
| Cadik | dL* <= 2 (reference) | 0.5811 | Proposed, RGB only (frozen) | 0.5248 | GPEP/COPD 2026 | 0.3981 | 1 | 1.000 |
| Cadik | dL* <= 3 | 0.5822 | Proposed, RGB only (frozen) | 0.5259 | GPEP/COPD 2026 | 0.4027 | 1 | 1.000 |
| Cadik | dL* <= 5 | 0.5870 | Proposed, RGB only (frozen) | 0.5323 | GPEP/COPD 2026 | 0.4156 | 1 | 0.987 |
| Cadik | d(BT.709 luma) <= 2 | 0.5687 | Proposed, RGB only (frozen) | 0.5122 | GPEP/COPD 2026 | 0.3928 | 1 | 0.908 |
| Kodak-24 | dL* <= 0.5 | 0.2837 | Proposed, RGB only (frozen) | 0.2706 | DeColorful-Net (expert A) | 0.1971 | 1 | 0.964 |
| Kodak-24 | dL* <= 1 | 0.2854 | Proposed, RGB only (frozen) | 0.2726 | DeColorful-Net (expert A) | 0.1990 | 1 | 0.964 |
| Kodak-24 | dL* <= 2 (reference) | 0.2898 | Proposed, RGB only (frozen) | 0.2768 | DeColorful-Net (expert A) | 0.2022 | 1 | 1.000 |
| Kodak-24 | dL* <= 3 | 0.2954 | Proposed, RGB only (frozen) | 0.2822 | DeColorful-Net (expert A) | 0.2057 | 1 | 0.964 |
| Kodak-24 | dL* <= 5 | 0.3094 | Proposed, RGB only (frozen) | 0.2957 | DeColorful-Net (expert A) | 0.2168 | 1 | 0.964 |
| Kodak-24 | d(BT.709 luma) <= 2 | 0.2623 | Proposed, RGB only (frozen) | 0.2513 | DeColorful-Net (expert A) | 0.2315 | 1 | 0.964 |

## Which method has rows on which set

Every method that we can run is run on every set, and every version of a method (two forms of Lu RT, three DeColorful-Net styles, two of ours) gets a row on every set. Released pictures exist only for the sets their authors chose, one picture per image and method.

| Method | Source | Version of | Color250 (images) | Cadik (images) | Kodak-24 (images) |
|---|---|---|---|---|---|
| BT.709 | run by us | — | 250 | 25 | 24 |
| BT.709 + stretch | run by us | — | 250 | 25 | 24 |
| Bala 2004 | authors' released pictures | — | not released | 25 | not released |
| CIE Y | authors' released pictures | — | 250 | 25 | not released |
| DeColorful-Net (expert A) | official code, run by us | DeColorful-Net | 250 | 25 | 24 |
| DeColorful-Net (expert B) | official code, run by us | DeColorful-Net | 250 | 25 | 24 |
| DeColorful-Net (expert C) | official code, run by us | DeColorful-Net | 250 | 25 | 24 |
| GPEP/COPD 2026 | official code, run by us | — | 250 | 25 | 24 |
| Gooch 2005 | authors' released pictures | — | 250 | 25 | not released |
| Grundland 2007 | authors' released pictures | — | 250 | 25 | not released |
| Lu 2012 | authors' released pictures | — | 250 | not released | not released |
| Lu 2014 | authors' released pictures | — | 250 | not released | not released |
| Lu RT (brief text) | run by us | Lu RT | 250 | 25 | 24 |
| Lu RT (code) | run by us | Lu RT | 250 | 25 | 24 |
| Neumann 2007 | authors' released pictures | — | not released | 25 | not released |
| Proposed (frozen) | run by us | — | 250 | 25 | 24 |
| Proposed, RGB only (frozen) | run by us | Proposed | 250 | 25 | 24 |
| Rasche 2005 | authors' released pictures | — | not released | 25 | not released |
| Smith 2008 | authors' released pictures | — | 250 | 25 | not released |
| cv2decolor | run by us | — | 250 | 25 | 24 |

## E3 -- What BT.709 does to dL* <= 2 pairs

Mean over images of the share of near-iso-luminant pairs (dL* <= 2, 200 000 sampled per image) that BT.709 maps closer than tau grey levels (0-100 scale).

| tau | Color250 | Cadik | Kodak-24 |
|---|---|---|---|
| 1 | 54.4 % | 48.1 % | 49.6 % |
| 5 | 96.4 % | 91.7 % | 97.4 % |
| 10 | 98.6 % | 97.1 % | 99.6 % |
| 20 | 99.9 % | 99.4 % | 100.0 % |
| 40 | 100.0 % | 100.0 % | 100.0 % |

Histogram data: E3_hist.csv; figure: E3_hist.png

## Check -- Phase B's numbers after adding methods

Every per-image number of the first scoring (all methods scored then, the frozen method's five seeds included) against this run.

| Set | Numbers | Compared | Largest relative difference | Unchanged |
|---|---|---|---|---|
| Color250 | contrast metrics | 46750 | 0.0e+00 | yes |
| Color250 | NIQE, BRISQUE | 8500 | 0.0e+00 | yes |
| Cadik | contrast metrics | 4950 | 0.0e+00 | yes |
| Cadik | NIQE, BRISQUE | 900 | 0.0e+00 | yes |
| Kodak-24 | contrast metrics | 2904 | 0.0e+00 | yes |
| Kodak-24 | NIQE, BRISQUE | 528 | 0.0e+00 | yes |
