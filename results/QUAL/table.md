# QUAL -- Pictures: how each was chosen

_qualitative.py, 28 Dec 2026 05:28. The images were chosen by the rule in the script's header, written before any picture was made; seed 0 (the deployed file)._

## Test-set figures

In the pictures, * marks the best method of other authors on that image.

| Set (images) | Rule | Image | E proposed | Best method of other authors | E | Difference |
|---|---|---|---|---|---|---|
| Color250 (246) | 90th percentile | 115.png | 0.873 | Lu 2014 | 0.841 | +0.032 |
| Color250 (246) | median | 144.png | 0.911 | GPEP/COPD 2026 | 0.912 | -0.000 |
| Color250 (246) | 10th percentile | 81.png | 0.824 | GPEP/COPD 2026 | 0.875 | -0.051 |
| Color250 (246) | worst | 201.png | 0.721 | Lu 2014 | 0.947 | -0.226 |
| Cadik (25) | 90th percentile | IM2-color.png | 0.927 | cv2decolor | 0.895 | +0.032 |
| Cadik (25) | median | Sunrise312.png | 0.837 | Lu RT (brief text) | 0.834 | +0.004 |
| Cadik (25) | 10th percentile | ColorsPastel.png | 0.890 | GPEP/COPD 2026 | 0.911 | -0.021 |
| Cadik (25) | worst | girl.png | 0.868 | Rasche 2005 | 0.910 | -0.042 |
| Kodak-24 (24) | 90th percentile | kodim01.png | 0.911 | GPEP/COPD 2026 | 0.870 | +0.042 |
| Kodak-24 (24) | median | kodim11.png | 0.892 | GPEP/COPD 2026 | 0.885 | +0.007 |
| Kodak-24 (24) | 10th percentile | kodim06.png | 0.936 | GPEP/COPD 2026 | 0.953 | -0.016 |
| Kodak-24 (24) | worst | kodim15.png | 0.869 | cv2decolor | 0.896 | -0.027 |

## Failure cases

The number beside each row of the picture is E(proposed) - E(BT.709).

| Set | Image | E proposed | E BT.709 | Difference | Below BT.709 |
|---|---|---|---|---|---|
| Color250 | 29.png | 0.706 | 0.857 | -0.151 | yes |
| Color250 | 201.png | 0.721 | 0.861 | -0.140 | yes |
| Color250 | 247.png | 0.857 | 0.972 | -0.114 | yes |
| Cadik | butterfly.png | 0.888 | 0.902 | -0.014 | yes |
| Cadik | 34445.png | 0.923 | 0.921 | +0.002 | no (the smallest gain) |
| Cadik | girl.png | 0.868 | 0.867 | +0.002 | no (the smallest gain) |
| Kodak-24 | kodim06.png | 0.936 | 0.940 | -0.004 | yes |
| Kodak-24 | kodim20.png | 0.938 | 0.938 | +0.000 | no (the smallest gain) |
| Kodak-24 | kodim15.png | 0.869 | 0.865 | +0.003 | no (the smallest gain) |

## Ablation figures (development images, seed 0)

Redrawn from the stored picks: 48 of 48 pictures give the stored E.

| Figure | Rule | Image | Arm | E |
|---|---|---|---|---|
| weights (D5) | 90th percentile | tenniscourt49.tif | Simplex (convex) (reference) | 0.815 |
| weights (D5) | 90th percentile | tenniscourt49.tif | Affine (negative weights allowed, sum-to-one, clipped) | 0.882 |
| weights (D5) | median | park_126.jpg | Simplex (convex) (reference) | 0.914 |
| weights (D5) | median | park_126.jpg | Affine (negative weights allowed, sum-to-one, clipped) | 0.926 |
| weights (D5) | 10th percentile | viaduct_213.jpg | Simplex (convex) (reference) | 0.960 |
| weights (D5) | 10th percentile | viaduct_213.jpg | Affine (negative weights allowed, sum-to-one, clipped) | 0.950 |
| weights (D5) | worst | desert_186.jpg | Simplex (convex) (reference) | 0.571 |
| weights (D5) | worst | desert_186.jpg | Affine (negative weights allowed, sum-to-one, clipped) | 0.270 |
| selector (A2) | 90th percentile | 0407.png | RGB + C, affine, learned ViT | 0.821 |
| selector (A2) | 90th percentile | 0407.png | RGB + C, affine, Lu's energy (brief) | 0.846 |
| selector (A2) | median | chaparral19.tif | RGB + C, affine, learned ViT | 0.956 |
| selector (A2) | median | chaparral19.tif | RGB + C, affine, Lu's energy (brief) | 0.956 |
| selector (A2) | 10th percentile | baseballfield_118.jpg | RGB + C, affine, learned ViT | 0.915 |
| selector (A2) | 10th percentile | baseballfield_118.jpg | RGB + C, affine, Lu's energy (brief) | 0.907 |
| selector (A2) | worst | 0048.png | RGB + C, affine, learned ViT | 0.753 |
| selector (A2) | worst | 0048.png | RGB + C, affine, Lu's energy (brief) | 0.615 |
| codebook_size (A3) | 90th percentile | 0360.png | K = 16 | 0.805 |
| codebook_size (A3) | 90th percentile | 0360.png | K = 96 | 0.826 |
| codebook_size (A3) | median | 0414.png | K = 16 | 0.889 |
| codebook_size (A3) | median | 0414.png | K = 96 | 0.891 |
| codebook_size (A3) | 10th percentile | 0236.png | K = 16 | 0.933 |
| codebook_size (A3) | 10th percentile | 0236.png | K = 96 | 0.928 |
| codebook_size (A3) | worst | golfcourse56.tif | K = 16 | 0.684 |
| codebook_size (A3) | worst | golfcourse56.tif | K = 96 | 0.592 |
| clipping_cap (A3) | 90th percentile | 0189.png | Energy on the clipped grey, clipping cap 2 % | 0.870 |
| clipping_cap (A3) | 90th percentile | 0189.png | Energy on the clipped grey, clipping cap 5 % | 0.870 |
| clipping_cap (A3) | 90th percentile | 0189.png | Energy on the clipped grey, clipping cap 10 % | 0.870 |
| clipping_cap (A3) | 90th percentile | 0189.png | Energy on the clipped grey (what is shown) | 0.892 |
| clipping_cap (A3) | median | agricultural82.tif | Energy on the clipped grey, clipping cap 2 % | 0.832 |
| clipping_cap (A3) | median | agricultural82.tif | Energy on the clipped grey, clipping cap 5 % | 0.832 |
| clipping_cap (A3) | median | agricultural82.tif | Energy on the clipped grey, clipping cap 10 % | 0.832 |
| clipping_cap (A3) | median | agricultural82.tif | Energy on the clipped grey (what is shown) | 0.832 |
| clipping_cap (A3) | 10th percentile | center_56.jpg | Energy on the clipped grey, clipping cap 2 % | 0.955 |
| clipping_cap (A3) | 10th percentile | center_56.jpg | Energy on the clipped grey, clipping cap 5 % | 0.955 |
| clipping_cap (A3) | 10th percentile | center_56.jpg | Energy on the clipped grey, clipping cap 10 % | 0.955 |
| clipping_cap (A3) | 10th percentile | center_56.jpg | Energy on the clipped grey (what is shown) | 0.955 |
| clipping_cap (A3) | worst | 0385.png | Energy on the clipped grey, clipping cap 2 % | 0.887 |
| clipping_cap (A3) | worst | 0385.png | Energy on the clipped grey, clipping cap 5 % | 0.887 |
| clipping_cap (A3) | worst | 0385.png | Energy on the clipped grey, clipping cap 10 % | 0.887 |
| clipping_cap (A3) | worst | 0385.png | Energy on the clipped grey (what is shown) | 0.876 |
| cue_bank (A3) | 90th percentile | 0475.png | RGB only (A2's twin) | 0.861 |
| cue_bank (A3) | 90th percentile | 0475.png | RGB + C, affine, K = 64, Lu's energy (A2's best) (reference) | 0.884 |
| cue_bank (A3) | median | 0446.png | RGB only (A2's twin) | 0.927 |
| cue_bank (A3) | median | 0446.png | RGB + C, affine, K = 64, Lu's energy (A2's best) (reference) | 0.930 |
| cue_bank (A3) | 10th percentile | baseballfield_111.jpg | RGB only (A2's twin) | 0.916 |
| cue_bank (A3) | 10th percentile | baseballfield_111.jpg | RGB + C, affine, K = 64, Lu's energy (A2's best) (reference) | 0.904 |
| cue_bank (A3) | worst | 0048.png | RGB only (A2's twin) | 0.859 |
| cue_bank (A3) | worst | 0048.png | RGB + C, affine, K = 64, Lu's energy (A2's best) (reference) | 0.712 |

## Why BRISQUE is worse than BT.709's (diagnostic, post hoc)

Spearman correlation with BRISQUE(proposed) - BRISQUE(BT.709); Holm over this table.

| Set | n | Against | rho | p (Holm) | Median of the quantity | Median BRISQUE difference |
|---|---|---|---|---|---|---|
| Color250 | 246 | length of the weight vector |w| | -0.038 | 1.000 | 1.26 | +5.17 |
| Color250 | 246 | clipped pixels (%) | +0.510 | 8.7e-17 | 14.1 | +5.17 |
| Cadik | 25 | length of the weight vector |w| | +0.026 | 1.000 | 1.46 | +3.60 |
| Cadik | 25 | clipped pixels (%) | +0.024 | 1.000 | 15.7 | +3.60 |
| Kodak-24 | 24 | length of the weight vector |w| | -0.144 | 1.000 | 1.34 | +2.06 |
| Kodak-24 | 24 | clipped pixels (%) | +0.424 | 0.233 | 3.27 | +2.06 |
| All | 295 | length of the weight vector |w| | -0.056 | 1.000 | 1.32 | +4.27 |
| All | 295 | clipped pixels (%) | +0.466 | 1.8e-16 | 13.4 | +4.27 |

Gallery of all 299 test images with every method: `QUAL/gallery/index.html` (open it in a browser).

