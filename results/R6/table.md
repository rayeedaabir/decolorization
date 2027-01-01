# R6 -- every arm against its table's best arm

_r6_review.py, 14 Dec 2026 05:15. Per-image E (mean over the seeds in which the image was held out): Wilcoxon signed-rank vs the best arm, Holm within the table, rank-biserial r; seed means: paired t, Holm. 'Best' = the best candidate arm; rows marked 'not a candidate' (reference points, cost references, BT.709) are compared with it but cannot be chosen (a positive dE there means that row beats our best candidate). Eligible = not significantly worse than the best per image. Which eligible arm is cheaper or simpler is a judgement per table and is not decided here._

## D1 -- Cue-bank composition

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| RGB **[best]** | 0.8744 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.778 | 0.97 | 16 |
| RGB + MSR | 0.8719 | -0.0023 / -0.0018 | 1.7e-24 | -0.332 | 0.007 | no | 155024 | 0.779 | 16.22 | 16 |
| RGB + C (reference) | 0.8692 | -0.0059 / -0.0031 | 1.1e-53 | -0.502 | 0.002 | no | 155024 | 0.779 | 4.50 | 16 |
| RGB + MSR + C | 0.8657 | -0.0084 / -0.0058 | 4.7e-74 | -0.594 | 6.9e-04 | no | 155024 | 0.777 | 20.03 | 16 |
| RGB + C + (1-C) | 0.8609 | -0.0138 / -0.0088 | 1.5e-111 | -0.731 | 3.1e-04 | no | 155024 | 0.778 | 4.60 | 16 |
| RGB + MSR + C + (1-C) | 0.8556 | -0.0196 / -0.0112 | 1.9e-119 | -0.757 | 1.8e-04 | no | 155024 | 0.779 | 20.10 | 16 |

## D2 -- Definition of the chroma axis

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| RGB-PCA 2nd component **[best]** | 0.8707 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.775 | 3.25 | 16 |
| Chroma magnitude sqrt(a*^2 + b*^2) | 0.8705 | -0.0003 / -0.0001 | 0.014 | -0.080 | 0.739 | no | 155024 | 0.777 | 4.47 | 16 |
| Fixed a* | 0.8694 | -0.0012 / -0.0002 | 4.8e-04 | -0.120 | 0.142 | no | 155024 | 0.776 | 4.37 | 16 |
| Leading eigenvector of (a*, b*) (reference) | 0.8692 | -0.0020 / -0.0005 | 9.3e-07 | -0.167 | 0.007 | no | 155024 | 0.779 | 5.05 | 16 |
| Fixed b* | 0.8672 | -0.0030 / -0.0005 | 5.7e-09 | -0.198 | 0.021 | no | 155024 | 0.779 | 4.36 | 16 |
| YCbCr Cb / Cr (two cues) | 0.8627 | -0.0079 / -0.0053 | 5.6e-84 | -0.643 | 4.2e-04 | no | 155024 | 0.784 | 2.13 | 16 |

## D3 -- Colour space for the chroma cue

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| CIELUV **[best]** | 0.8697 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.775 | 5.75 | 16 |
| CIELAB (reference) | 0.8692 | -0.0009 / -0.0002 | 0.017 | -0.091 | 0.375 | no | 155024 | 0.779 | 5.03 | 16 |
| Oklab | 0.8689 | -0.0009 / +0.0000 | 0.927 | -0.003 | 0.375 | yes | 155024 | 0.778 | 7.19 | 16 |
| YCbCr (linear, cheap) | 0.8682 | -0.0008 / -0.0001 | 0.046 | -0.075 | 0.238 | no | 155024 | 0.778 | 1.64 | 16 |

## D4 -- Cue normalisation

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Percentile clip (1-99 %) + rescale **[best]** | 0.8725 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.772 | 4.89 | 16 |
| Fixed global range (no per-image stretch) | 0.8710 | -0.0013 / +0.0006 | 0.014 | 0.088 | 0.185 | yes | 155024 | 0.771 | 4.49 | 16 |
| Per-image min-max (reference) | 0.8692 | -0.0036 / -0.0000 | 0.075 | -0.059 | 0.185 | yes | 155024 | 0.779 | 4.86 | 16 |

## D5 -- Weight constraint

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Affine (negative weights allowed, sum-to-one, clipped) **[best]** | 0.8905 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.782 |  | 16 |
| Simplex (convex) (reference) | 0.8692 | -0.0221 / -0.0129 | 1.4e-87 | -0.646 | 9.7e-05 | no | 155024 | 0.779 |  | 16 |
| Non-negative, no sum-to-one (+ rescale) | 0.8479 | -0.0433 / -0.0164 | 2.9e-126 | -0.777 | 1.8e-05 | no | 155024 | 0.783 |  | 16 |

## D7 -- Screening metric used to score prototypes

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| tau 5..40, 10 000 pairs **[best]** | 0.8696 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.777 |  | 16 |
| Full metric | 0.8692 | -0.0005 / +0.0000 | 0.860 | -0.036 | 1.000 | yes | 155024 | 0.776 |  | 16 |
| tau 5..40, 2500 pairs (reference) | 0.8692 | -0.0010 / +0.0000 | 0.960 | -0.002 | 1.000 | yes | 155024 | 0.779 |  | 16 |
| tau 1..40, 2500 pairs | 0.8683 | -0.0013 / +0.0000 | 0.643 | -0.055 | 0.839 | yes | 155024 | 0.777 |  | 16 |

## D8 -- Codebook size K

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| K = 64 **[best]** | 0.8706 | +0.0000 / +0.0000 | — | — | — | yes | 158144 | 0.779 |  | 64 |
| K = 24 | 0.8701 | -0.0007 / -0.0009 | 4.8e-15 | -0.257 | 1.000 | no | 155544 | 0.779 |  | 24 |
| K = 32 | 0.8695 | -0.0018 / -0.0006 | 4.6e-08 | -0.178 | 1.000 | no | 156064 | 0.779 |  | 32 |
| K = 16 (reference) | 0.8692 | -0.0021 / -0.0015 | 6.0e-25 | -0.339 | 1.000 | no | 155024 | 0.779 |  | 16 |
| K = 12 | 0.8668 | -0.0031 / -0.0023 | 4.5e-40 | -0.435 | 0.440 | no | 154764 | 0.775 |  | 12 |
| K = 8 | 0.8666 | -0.0046 / -0.0023 | 5.5e-45 | -0.462 | 0.310 | no | 154504 | 0.779 |  | 8 |
| K = 4 | 0.8616 | -0.0093 / -0.0054 | 1.6e-78 | -0.614 | 0.003 | no | 154244 | 0.777 |  | 4 |

## D9 -- Codebook construction method

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Lu et al. 66-point RGB grid **[best]** | 0.8747 | +0.0000 / +0.0000 | — | — | — | yes | 158274 | 0.777 |  | 66 |
| E-weighted greedy coverage | 0.8740 | -0.0008 / -0.0009 | 3.6e-12 | -0.226 | 0.335 | no | 155024 | 0.777 |  | 16 |
| k-medoids + BT.709 | 0.8714 | -0.0034 / -0.0021 | 6.6e-37 | -0.414 | 0.013 | no | 155024 | 0.776 |  | 16 |
| k-means + BT.709 (reference) | 0.8692 | -0.0064 / -0.0036 | 4.6e-63 | -0.547 | 0.006 | no | 155024 | 0.779 |  | 16 |
| GMM means + BT.709 | 0.8684 | -0.0064 / -0.0027 | 5.6e-50 | -0.485 | 0.013 | no | 155024 | 0.781 |  | 16 |
| Uniform simplex grid, 16 points | 0.8652 | -0.0100 / -0.0039 | 3.0e-56 | -0.528 | 9.2e-05 | no | 155024 | 0.776 |  | 16 |

## D10 -- BT.709 prototype and prototype distinctness

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| K = 16 without forced BT.709 **[best]** | 0.8695 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.781 |  | 16 |
| K = 16 with BT.709 as P0 (reference) | 0.8692 | -0.0012 / +0.0000 | 1.000 | 0.001 | 0.936 | yes | 155024 | 0.779 |  | 16 |
| K = 15: prototype nearest BT.709 removed | 0.8680 | -0.0015 / +0.0000 | 1.000 | -0.010 | 0.936 | yes | 154959 | 0.779 |  | 15 |

## D11 -- Target distribution

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Soft, T = 0.02 (reference) **[best]** | 0.8692 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.779 |  | 16 |
| Soft, T = 0.01 | 0.8683 | -0.0002 / +0.0000 | 0.729 | 0.015 | 0.473 | yes | 155024 | 0.779 |  | 16 |
| Soft, T = 0.05 | 0.8679 | -0.0002 / +0.0000 | 6.0e-04 | -0.160 | 0.473 | no | 155024 | 0.782 |  | 16 |
| Soft, T = 0.1 | 0.8678 | +0.0001 / +0.0000 | 7.8e-05 | -0.171 | 0.473 | no | 155024 | 0.779 |  | 16 |
| Soft, T = 0.005 | 0.8672 | -0.0011 / +0.0000 | 0.150 | -0.076 | 0.367 | yes | 155024 | 0.780 |  | 16 |
| Hard (one-hot arg-max) | 0.8653 | -0.0032 / +0.0000 | 3.0e-06 | -0.203 | 0.110 | no | 155024 | 0.789 |  | 16 |

## D12 -- Loss

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| KL to soft targets (reference) **[best]** | 0.8692 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.779 |  | 16 |
| Cross-entropy to hard targets | 0.8653 | -0.0032 / +0.0000 | 6.0e-07 | -0.203 | 0.022 | no | 155024 | 0.781 |  | 16 |
| Expected-E (maximise sum softmax * E) | 0.8438 | -0.0251 / -0.0065 | 5.5e-88 | -0.694 | 1.0e-05 | no | 155024 | 0.784 |  | 16 |

## D13 -- Selection vs regression

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Exhaustive scoring of all K (quick metric) (not a candidate) | 0.8798 | +0.0114 / +0.0013 | 6.7e-114 | 0.917 | 5.0e-05 | — |  |  |  | 16 |
| Selection (reference) **[best]** | 0.8692 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.779 |  | 16 |
| Regression, softmax-parameterised | 0.8567 | -0.0117 / -0.0012 | 2.5e-29 | -0.365 | 0.013 | no | 154244 | 0.777 |  | 16 |
| Regression, unconstrained | 0.8483 | -0.0204 / -0.0059 | 2.4e-55 | -0.510 | 0.013 | no | 154244 | 0.781 |  | 16 |
| Regression, simplex-projected | 0.8478 | -0.0208 / -0.0057 | 2.8e-76 | -0.602 | 0.013 | no | 154244 | 0.780 |  | 16 |
| Best single global weighting | 0.8448 | -0.0242 / -0.0078 | 1.6e-91 | -0.680 | 8.3e-05 | no |  |  |  | 16 |
| BT.709 (fixed) (not a candidate) | 0.8398 | -0.0290 / -0.0104 | 1.4e-88 | -0.671 | 2.3e-05 | — |  |  |  | 16 |

## D14 -- Selector family

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| ViT (reference) **[best]** | 0.8692 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.779 |  | 16 |
| Gradient-boosted trees | 0.8661 | -0.0020 / +0.0000 | 0.387 | -0.052 | 0.065 | yes | 0 | 5.852 |  | 16 |
| MobileNetV3-Small (pretrained) | 0.8653 | -0.0031 / +0.0000 | 9.0e-06 | -0.183 | 0.045 | no | 1534256 | 2.502 |  | 16 |
| kNN on colour histograms | 0.8643 | -0.0041 / +0.0000 | 1.2e-04 | -0.159 | 0.008 | no | 0 | 0.982 |  | 16 |
| MLP on colour histograms | 0.8642 | -0.0040 / +0.0000 | 0.975 | -0.001 | 0.101 | yes | 167824 | 0.139 |  | 16 |
| No learning: Lu et al.'s energy picks the prototype (code form) | 0.8637 | -0.0055 / -0.0014 | 2.5e-26 | -0.376 | 3.5e-04 | no |  | 1.185 |  | 16 |
| ResNet-18 (pretrained; large reference) | 0.8633 | -0.0048 / +0.0000 | 3.4e-12 | -0.280 | 0.138 | no | 11184720 | 12.945 |  | 16 |
| ShuffleNetV2 x0.5 (pretrained) | 0.8632 | -0.0047 / +0.0000 | 1.3e-08 | -0.230 | 0.031 | no | 358192 | 3.604 |  | 16 |
| Small CNN | 0.8612 | -0.0071 / +0.0000 | 2.7e-07 | -0.211 | 0.009 | no | 166032 | 5.237 |  | 16 |
| Linear (softmax regression) on colour histograms | 0.8573 | -0.0117 / +0.0000 | 8.1e-18 | -0.347 | 1.0e-03 | no | 8304 | 0.117 |  | 16 |

## D15 -- ViT architecture

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| patch 8 **[best]** | 0.8697 | +0.0000 / +0.0000 | — | — | — | yes | 130448 | 2.353 |  | 16 |
| depth 3, width 64, heads 4, patch 16 (reference) | 0.8692 | -0.0012 / +0.0000 | 0.194 | -0.076 | 1.000 | yes | 155024 | 0.779 |  | 16 |
| width 96 | 0.8691 | -0.0008 / +0.0000 | 0.905 | 0.005 | 1.000 | yes | 306256 | 0.966 |  | 16 |
| heads 8 | 0.8689 | -0.0010 / +0.0000 | 0.329 | -0.059 | 1.000 | yes | 155024 | 1.010 |  | 16 |
| width 32 | 0.8686 | -0.0008 / +0.0000 | 7.6e-05 | -0.178 | 0.833 | no | 52944 | 0.680 |  | 16 |
| depth 4 | 0.8677 | -0.0027 / +0.0000 | 0.178 | -0.082 | 0.866 | yes | 188496 | 0.982 |  | 16 |
| patch 32 | 0.8656 | -0.0041 / +0.0000 | 9.9e-16 | -0.326 | 0.115 | no | 299408 | 0.876 |  | 16 |
| heads 2 | 0.8654 | -0.0041 / +0.0000 | 2.1e-05 | -0.188 | 0.099 | no | 155024 | 0.683 |  | 16 |
| depth 2 | 0.8649 | -0.0049 / +0.0000 | 4.5e-13 | -0.301 | 0.014 | no | 121552 | 0.579 |  | 16 |

## D16 -- Thumbnail resolution

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| 224 px **[best]** | 0.8708 | +0.0000 / +0.0000 | — | — | — | yes | 163472 | 1.836 |  | 16 |
| 160 px | 0.8697 | -0.0014 / +0.0000 | 0.019 | -0.108 | 0.290 | no | 157328 | 1.030 |  | 16 |
| 128 px (reference) | 0.8692 | -0.0022 / +0.0000 | 4.6e-06 | -0.206 | 0.041 | no | 155024 | 0.779 |  | 16 |
| 96 px | 0.8666 | -0.0035 / +0.0000 | 1.4e-11 | -0.291 | 0.025 | no | 153232 | 0.605 |  | 16 |
| 64 px | 0.8653 | -0.0056 / +0.0000 | 4.2e-22 | -0.392 | 0.013 | no | 151952 | 0.488 |  | 16 |

## D17 -- Training hyperparameters

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| 120 epochs **[best]** | 0.8704 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.784 |  | 16 |
| lr 1e-3 | 0.8693 | -0.0007 / +0.0000 | 1.000 | 0.023 | 0.448 | yes | 155024 | 0.782 |  | 16 |
| lr 3e-4, 60 epochs, batch 16, no aug (reference) | 0.8692 | -0.0015 / +0.0000 | 1.000 | -0.010 | 0.399 | yes | 155024 | 0.779 |  | 16 |
| flip augmentation | 0.8692 | -0.0009 / +0.0000 | 0.394 | 0.075 | 0.399 | yes | 155024 | 0.777 |  | 16 |
| batch 8 | 0.8687 | -0.0016 / +0.0000 | 1.000 | 0.009 | 0.144 | yes | 155024 | 0.782 |  | 16 |
| lr 1e-4 | 0.8681 | -0.0019 / +0.0000 | 0.014 | -0.124 | 0.166 | no | 155024 | 0.784 |  | 16 |
| batch 32 | 0.8671 | -0.0029 / +0.0000 | 1.000 | -0.041 | 0.274 | yes | 155024 | 0.774 |  | 16 |
| 30 epochs | 0.8663 | -0.0035 / +0.0000 | 2.7e-04 | -0.172 | 0.374 | no | 155024 | 0.782 |  | 16 |

## D18 -- Inference rule

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Hard arg-max (reference) **[best]** | 0.8692 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.779 |  | 16 |
| Top-2 softmax-weighted blend | 0.8647 | -0.0042 / -0.0005 | 1.8e-14 | -0.249 | 0.011 | no | 155024 | 0.785 |  | 16 |
| Full softmax-weighted blend | 0.8577 | -0.0113 / -0.0050 | 7.2e-88 | -0.646 | 0.002 | no | 155024 | 0.779 |  | 16 |

## D21q -- Cue arithmetic: float32 vs float64 (quality side of D21)

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| float64 (reference) **[best]** | 0.8692 | +0.0000 / +0.0000 | — | — | — | yes | 155024 | 0.779 |  | 16 |
| float32 | 0.8691 | -0.0001 / +0.0000 | 0.952 | 0.009 | 0.361 | yes | 155024 | 0.775 |  | 16 |

## D23 -- Candidate set x selection rule (vs Lu et al.'s real-time method)

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Lu's 66-point RGB grid + Lu's energy (brief's text) **[best]** | 0.8803 | +0.0000 / +0.0000 | — | — | — | yes |  | 3.226 |  | 66 |
| Our codebook + Lu's energy (brief's text) | 0.8753 | -0.0046 / -0.0040 | 1.7e-119 | -0.756 | 1.8e-04 | no |  | 1.303 |  | 16 |
| Lu's 66-point RGB grid + learned ViT | 0.8747 | -0.0050 / -0.0002 | 3.0e-27 | -0.395 | 6.7e-04 | no | 158274 | 0.777 |  | 66 |
| Our codebook (K = 16, RGB + C) + learned ViT (reference) | 0.8692 | -0.0115 / -0.0053 | 1.9e-110 | -0.726 | 4.7e-05 | no | 155024 | 0.779 |  | 16 |
| Lu's 66-point RGB grid + Lu's energy (code form) = Lu RT | 0.8664 | -0.0143 / -0.0061 | 1.1e-110 | -0.756 | 8.0e-05 | no |  | 3.564 |  | 66 |
| Our codebook + Lu's energy (code form) | 0.8637 | -0.0170 / -0.0093 | 5.0e-160 | -0.877 | 8.0e-06 | no |  | 1.185 |  | 16 |

## A2 -- Interactions found in Phase A: cue bank x weight constraint x selection rule (post-hoc)

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| Cost reference: RGB + C, affine, exhaustive quick-metric scoring (not a candidate) | 0.9025 | +0.0015 / +0.0008 | 1.6e-08 | 0.184 | 0.044 | — |  |  |  | 16 |
| RGB + C, affine, K = 64, Lu's energy (brief) **[best]** | 0.9012 | +0.0000 / +0.0000 | — | — | — | yes |  | 3.131 |  | 64 |
| RGB, affine, K = 64, Lu's energy (brief) | 0.8986 | -0.0025 / -0.0018 | 3.2e-16 | -0.270 | 0.007 | no |  | 3.076 |  | 64 |
| RGB + C, affine, Lu's energy (brief) | 0.8967 | -0.0043 / -0.0014 | 5.4e-26 | -0.349 | 0.003 | no |  | 1.163 |  | 16 |
| RGB, affine, K = 64, 224-px thumbnail, learned ViT | 0.8961 | -0.0047 / -0.0035 | 5.0e-26 | -0.347 | 0.001 | no | 166592 | 1.839 |  | 64 |
| RGB + C, affine, K = 64, 224-px thumbnail, learned ViT | 0.8960 | -0.0051 / -0.0002 | 1.4e-10 | -0.226 | 0.020 | no | 166592 | 1.841 |  | 64 |
| RGB, affine, Lu's energy (brief) | 0.8959 | -0.0051 / -0.0036 | 1.3e-43 | -0.457 | 2.4e-04 | no |  | 1.147 |  | 16 |
| RGB, affine, ViT top 3 + Lu's energy (brief) picks | 0.8957 | -0.0050 / -0.0039 | 7.8e-43 | -0.452 | 1.9e-04 | no | 155024 | 1.446 |  | 16 |
| RGB + C, affine, ViT top 3 + Lu's energy (brief) picks | 0.8956 | -0.0053 / -0.0016 | 1.3e-26 | -0.354 | 0.004 | no | 155024 | 1.472 |  | 16 |
| RGB, affine, learned ViT | 0.8922 | -0.0085 / -0.0058 | 8.5e-59 | -0.531 | 1.9e-04 | no | 155024 | 0.782 |  | 16 |
| RGB + C, affine, learned ViT | 0.8905 | -0.0103 / -0.0030 | 2.4e-46 | -0.471 | 0.001 | no | 155024 | 0.782 |  | 16 |
| RGB + C, affine, MLP on colour histograms | 0.8892 | -0.0112 / -0.0028 | 4.4e-42 | -0.447 | 0.001 | no | 167824 | 0.139 |  | 16 |
| RGB, affine, MLP on colour histograms | 0.8889 | -0.0115 / -0.0054 | 9.9e-58 | -0.525 | 3.3e-04 | no | 167824 | 0.138 |  | 16 |
| Reference point: Lu's 66 RGB grid + Lu's energy (brief) (D23's best) (not a candidate) | 0.8803 | -0.0209 / -0.0100 | 1.6e-104 | -0.709 | 1.9e-04 | — |  | 3.226 |  | 66 |
| RGB, convex, Lu's energy (brief) | 0.8790 | -0.0222 / -0.0109 | 6.1e-112 | -0.735 | 1.9e-04 | no |  | 1.132 |  | 16 |
| RGB + C, convex, Lu's energy (brief) | 0.8753 | -0.0256 / -0.0142 | 1.7e-131 | -0.797 | 4.9e-05 | no |  | 1.303 |  | 16 |
| RGB, convex, learned ViT | 0.8744 | -0.0265 / -0.0138 | 7.2e-135 | -0.807 | 2.6e-04 | no | 155024 | 0.778 |  | 16 |
| RGB + C, convex, ViT top 3 + Lu's energy (brief) picks | 0.8741 | -0.0269 / -0.0146 | 7.0e-132 | -0.798 | 1.9e-04 | no | 155024 | 1.467 |  | 16 |
| RGB + C, convex, learned ViT (reference) | 0.8692 | -0.0324 / -0.0169 | 7.6e-144 | -0.833 | 6.3e-05 | no | 155024 | 0.779 |  | 16 |
| RGB + C, affine rescaled instead of clipped, learned ViT | 0.8471 | -0.0538 / -0.0229 | 1.6e-176 | -0.924 | 7.4e-06 | no | 155024 | 0.782 |  | 16 |

## A3 -- Checks on A2's best arm before the freeze: codebook size, energy on the shown (clipped) grey, clipping cap (post-hoc)

| Arm | Mean E | dE vs best (mean / median) | p (image, Holm) | r | p (seed, Holm) | Eligible | Params | Selector ms | Cue ms | K |
|---|---|---|---|---|---|---|---|---|---|---|
| K = 96 **[best]** | 0.9024 | +0.0000 / +0.0000 | — | — | — | yes |  | 4.363 |  | 96 |
| Energy on the clipped grey (what is shown) | 0.9023 | -0.0003 / +0.0000 | 0.725 | -0.011 | 0.611 | yes |  | 6.325 |  | 64 |
| RGB + C, affine, K = 64, Lu's energy (A2's best) (reference) | 0.9012 | -0.0015 / -0.0002 | 2.3e-05 | -0.143 | 2.1e-04 | no |  | 3.131 |  | 64 |
| Energy on the clipped grey, clipping cap 10 % | 0.9008 | -0.0017 / -0.0002 | 1.4e-05 | -0.149 | 0.003 | no |  | 6.762 |  | 64 |
| K = 48 | 0.9002 | -0.0022 / -0.0006 | 2.7e-13 | -0.244 | 0.003 | no |  | 2.580 |  | 48 |
| RGB only, energy on the clipped grey | 0.8996 | -0.0029 / -0.0021 | 1.5e-21 | -0.316 | 0.001 | no |  | 6.218 |  | 64 |
| K = 32 | 0.8991 | -0.0034 / -0.0009 | 6.5e-18 | -0.287 | 0.003 | no |  | 1.893 |  | 32 |
| Energy on the clipped grey, clipping cap 5 % | 0.8989 | -0.0038 / -0.0011 | 9.2e-21 | -0.311 | 3.1e-04 | no |  | 6.789 |  | 64 |
| RGB only (A2's twin) | 0.8986 | -0.0040 / -0.0023 | 8.2e-27 | -0.355 | 0.003 | no |  | 3.076 |  | 64 |
| K = 16 | 0.8967 | -0.0058 / -0.0019 | 4.7e-43 | -0.453 | 9.9e-04 | no |  | 1.163 |  | 16 |
| Energy on the clipped grey, clipping cap 2 % | 0.8955 | -0.0072 / -0.0021 | 1.7e-53 | -0.506 | 4.1e-05 | no |  | 6.805 |  | 64 |
| Reference point: Lu's 66 RGB grid + Lu's energy (brief) (not a candidate) | 0.8803 | -0.0224 / -0.0104 | 4.5e-117 | -0.750 | 8.6e-05 | — |  | 3.226 |  | 66 |

