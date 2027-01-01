# All result tables, compiled from the CSV files of the experiments

_Written by paper_tables.py. Each table below is the table.md its experiment script wrote from its own CSV (path given); nothing was typed by hand. Re-run `python src/paper_tables.py` after more runs._

## Status

| Table | Status | Folder | Command |
|---|---|---|---|
| REF -- Reference model | done 13 Dec 2026 | `results/REF/` | `python src/ablate.py --study REF` |
| D1 -- Cue-bank composition | done 13 Dec 2026 | `results/D1/` | `python src/ablate.py --study D1` |
| D2 -- Definition of the chroma axis | done 13 Dec 2026 | `results/D2/` | `python src/ablate.py --study D2` |
| D3 -- Colour space for the chroma cue | done 13 Dec 2026 | `results/D3/` | `python src/ablate.py --study D3` |
| D4 -- Cue normalisation | done 13 Dec 2026 | `results/D4/` | `python src/ablate.py --study D4` |
| D5 -- Weight constraint | done 13 Dec 2026 | `results/D5/` | `python src/ablate.py --study D5` |
| D6 -- Oracle search | done 13 Dec 2026 | `results/D6/` | `python src/oracle_study.py` |
| D7 -- Screening metric used to score prototypes | done 13 Dec 2026 | `results/D7/` | `python src/ablate.py --study D7` |
| D8 -- Codebook size K (also S3: oracle / ceiling / realized per K) | done 13 Dec 2026 | `results/D8/` | `python src/ablate.py --study D8` |
| D9 -- Codebook construction method | done 13 Dec 2026 | `results/D9/` | `python src/ablate.py --study D9` |
| D10 -- BT.709 prototype and prototype distinctness | done 13 Dec 2026 | `results/D10/` | `python src/ablate.py --study D10` |
| D11 -- Target distribution | done 13 Dec 2026 | `results/D11/` | `python src/ablate.py --study D11` |
| D12 -- Loss | done 13 Dec 2026 | `results/D12/` | `python src/ablate.py --study D12` |
| D13 -- Selection vs regression | done 13 Dec 2026 | `results/D13/` | `python src/ablate.py --study D13` |
| D14 -- Selector family | done 14 Dec 2026 | `results/D14/` | `python src/ablate.py --study D14` |
| D15 -- ViT architecture | done 13 Dec 2026 | `results/D15/` | `python src/ablate.py --study D15` |
| D16 -- Thumbnail resolution | done 13 Dec 2026 | `results/D16/` | `python src/ablate.py --study D16` |
| D17 -- Training hyperparameters | done 13 Dec 2026 | `results/D17/` | `python src/ablate.py --study D17` |
| D18 -- Inference rule | done 13 Dec 2026 | `results/D18/` | `python src/ablate.py --study D18` |
| D19 -- Temporal smoothing | done 16 Dec 15:11 | `results/D19/` | `python src/video_runtime.py --study D19` |
| D19S -- Temporal smoothing on a clip with scene changes (Phase C) | done 28 Dec 2026 | `results/D19S/` | `python src/video_runtime.py --study D19S` |
| D21 -- Cue arithmetic float32 vs float64 (quality side of D21; timing in bench_pipeline) | done 13 Dec 2026 | `results/D21q/` | `python src/ablate.py --study D21q` |
| D22 -- Selector runtime and precision | done 16 Dec 15:11 | `results/D22/` | `python src/video_runtime.py --study D22` |
| D20 -- Resolution of the chroma cue's statistics | done 14 Dec 2026 | `results/D20/` | `python src/d20_cue_resolution.py` |
| A2 -- Interactions found in Phase A: cue bank x weight constraint x selection rule (post-hoc) | done 14 Dec 2026 | `results/A2/` | `python src/ablate.py --study A2` |
| A3 -- Checks on A2's best arm before the freeze: codebook size, energy on the shown grey, clipping cap (post-hoc) | done 14 Dec 2026 | `results/A3/` | `python src/ablate.py --study A3` |
| D20F -- Resolution of the chroma cue's statistics, with the selection re-run (A2's best arm) | done 13 Dec 23:15 | `results/D20F/` | `python src/d20_cue_resolution.py --final` |
| D23 -- Candidate set x selection rule (Lu et al.'s real-time method) | done 13 Dec 2026 | `results/D23/` | `python src/ablate.py --study D23` |
| G1 -- Leave-one-source-out | done 13 Dec 2026 | `results/G1/` | `python src/generalize.py --test G1` |
| G2 -- Per-dataset gap to the oracle | done 16 Dec 2026 | `results/G2/` | `python src/generalize.py --test G2 [--frozen]` |
| S1 -- Non-concavity of E | done 13 Dec 16:43 | `results/S1/` | `python src/theory_stats.py` |
| S2 -- Quantisation bound | done 13 Dec 2026 | `results/S2/` | `python src/theory_stats.py (after REF)` |
| R6 -- Rule for the choice of a variant (every arm against its table's best arm) | done 14 Dec 2026 | `results/R6/` | `python src/r6_review.py` |
| Test sets + E1-E3 -- Comparison on the test sets; robustness of the evaluation | done 27 Dec 23:28 | `results/TEST/` | `python src/evaluate_test.py --nr` |
| E4 -- Metric validity against people (Cadik 2008) | done 16 Dec 2026 | `results/E4/` | `python src/e4_human.py --nr` |
| Recognition -- Test accuracy of two classifiers | done 26 Dec 2026 | `results/DOWNSTREAM/` | `python src/downstream.py` |
| Recognition, diagnostics -- Why Flowers-102 loses accuracy (post hoc, Phase C) | done 26 Dec 2026 | `results/DOWNSTREAM_POSTHOC/` | `python src/downstream_posthoc.py` |
| Pictures -- Qualitative figures, gallery, BRISQUE diagnostic (Phase C) | done 28 Dec 2026 | `results/QUAL/` | `python src/qualitative.py` |
| Speed-up check -- The fast path gives the frozen method's outputs (Phase C) | done 26 Dec 2026 | `results/EQUIV/` | `python src/equivalence.py` |
| G1F -- Leave-one-source-out, the frozen method (post hoc) | done 28 Dec 2026 | `results/G1F/` | `python src/generalize.py --test G1 --final` |
| Speed-up check, Lu RT -- Lu RT (brief) through the same fast code gives its own outputs | done 28 Dec 2026 | `results/EQUIV_LU/` | `python src/equivalence.py --lu` |
| Test-set diagnostics -- Clipped pixels; the method with at most 10 % clipped; photos shared by two test sets (post hoc) | done 28 Dec 2026 | `results/TESTDIAG/` | `python src/test_diagnostics.py --nr` |
| S7 -- Efficiency profiling | done 16 Dec 2026 | `results/S7/` | `python src/video_runtime.py --study S7` |
| Timing -- Latency per frame on the PC | done 29 Dec 2026 | `results/timing/` | `run_all.ps1 -Phase B (steps timing_1t, timing_0t, timing_sizes)` |
| Devices -- PC, laptop and Raspberry Pi 5: same outputs, latency, power, live runs | done 29 Dec 2026 | `results/DEVICES/` | `python src/device_tables.py (after copying the results of the laptop and the Pi)` |

## Environment of the runs on the PC

- Python 3.14.5 on Windows-11-10.0.26300-SP0
- Device: pc -- AMD Ryzen 5 7600X 6-Core Processor, Windows-11-10.0.26300-SP0, 6 cores / 12 threads, 31.1 GB RAM
- numpy 2.4.4
- cv2 5.0.0
- PIL 12.2.0
- scipy 1.18.0
- torch 2.13.0+cu126
- torchvision 0.28.0+cu126
- onnxruntime 1.32.0
- sklearn 1.10.0
- pyiqa 0.1.16
- GPU (training only): NVIDIA GeForce RTX 4060

## Code version (sha256, first 12)

| File | sha256 |
|---|---|
| m2common.py | c23130c8519b |
| m2setup.py | cf271a4adea4 |
| targets_v2.py | 4e04177da5fb |
| codebook_v2.py | 2c85595582ae |
| selectors_v2.py | 8f083bc1d6f0 |
| ablate.py | 38cb3977285c |
| generalize.py | 1d4308f0a366 |
| freeze.py | 0ae9f1a8668a |
| oracle_study.py | 682dc2bd55cd |
| theory_stats.py | bffd686ddbff |
| evaluate_test.py | 59dcc6027cad |
| e4_human.py | 6eae78739e2f |
| lu_rt.py | 7d924c81e84d |
| decolorizers.py | e922b05ea3c4 |
| d20_cue_resolution.py | 9a202c18bdf8 |
| r6_review.py | 61e0f0a82d37 |
| downstream.py | dda1d3a785b7 |
| video_runtime.py | da1c6ab8a32c |
| pipeline.py | bc1d361f845c |
| fast_metrics.py | 58f08e93ecc4 |
| metrics.py | a9f601b30266 |
| stats_tools.py | 5983e6abbad7 |
| paths.py | 4cba5ad8123a |
| fastpath.py | f3319bae4a7e |
| equivalence.py | 68d5669b804b |
| test_diagnostics.py | f565c580085b |
| device_check.py | 60def92d0962 |
| device_tables.py | a68eb596886e |
| pi_power_bench.py | d82ce95f0d38 |
| live_demo.py | 4c934b7ecc83 |
| external_methods.py | 27b8d976c8f5 |
| qualitative.py | 299ef0f5b7d0 |
| make_scene_clip.py | c03ac2e1f384 |
| downstream_posthoc.py | b062b9f17a19 |
| bench_pipeline.py | 638bd6ba8f27 |

## Frozen configuration

Frozen on: 2026-12-14 06:16
Method: the configuration of arm 'K = 96' of study A3 (ablate.py), codebook refitted on all 1670 development images; selection by Lu et al.'s energy (lu_brief), no neural network
Development result of that arm (held-out images, 5 seeds): E 0.902397, gain vs BT.709 7.45964 %
Deployed file: models/final_np.npz (= seed 0), sha256 9ca29e074b74
Prototypes: K = 96 (92 with a weight outside [0, 1]); codebook artifacts/codebooks/cb_rgbc_kmeans_k96_s0_c5171d13cf.npz
Lite variant (RGB only): models/lite_np.npz (= seed 0), sha256 6d26ba4a6132
Lite variant, development result: not measured at K = 96; nearest measured arm 'RGB only (A2's twin)' (K = 64), E 0.898614
Development pool: 1670 images (key cfb98594ff); test images used: 0
Settings not used by this method (no network is trained; they stay only because the configuration key includes them): selector, thumb, patch, dim, depth, heads, formulation, target, temp, loss, lr, epochs, bs, aug, infer

| Setting | Value |
|---|---|
| cues | R,G,B,CHROMA |
| targets | None |
| constraint | affine |
| screen | q5_2500 |
| cb_method | kmeans |
| K | 96 |
| bt709 | True |
| drop_nearest | False |
| selector | vit |
| thumb | 128 |
| patch | 16 |
| dim | 64 |
| depth | 3 |
| heads | 4 |
| formulation | select |
| target | soft |
| temp | 0.02 |
| loss | kl |
| lr | 0.0003 |
| epochs | 60 |
| bs | 16 |
| aug | none |
| infer | argmax |
| precision | float64 |
| virtual | lu_brief |

## Figures produced (results/...)

- S1/landscape_0054.png
- S1/landscape_0340.png
- S1/landscape_0544.png
- S1/landscape_baseballdiamond76.png
- TEST/E3_hist.png
- TEST/cd_Cadik.png
- TEST/cd_Color250.png
- TEST/cd_Kodak-24.png

## REF -- Reference model

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 16:15. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Reference (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Reference (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |

Source files: `REF/meta.json`, `REF/per_image.csv`, `REF/seed_means.csv`, `REF/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Reference (reference); written: 2026-12-13 16:15

## D1 -- Cue-bank composition

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm. Each cue bank has its own oracle targets.


_Written by ablate.py on 13 Dec 2026 20:08. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RGB | 0.8744 ± 0.0033 | +0.0059 [0.0038, 0.0081] | 0.8086 | 0.9788 | 0.1387 | 0.8831 | 0.0087 | 0.8842 | +4.12 % | 40.9 | 14/16 | 155024 | 0.778 | 0.0000 | 0.502 | 0.0032 |
| **RGB + C (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| RGB + MSR | 0.8719 ± 0.0039 | +0.0036 [0.0015, 0.0059] | 0.8066 | 0.9756 | 0.1374 | 0.8831 | 0.0112 | 0.8865 | +3.83 % | 44.1 | 16/16 | 155024 | 0.779 | 0.0000 | 0.284 | 0.0412 |
| RGB + C + (1-C) | 0.8609 ± 0.0044 | -0.0078 [-0.0100, -0.0057] | 0.7863 | 0.9820 | 0.1368 | 0.8729 | 0.0120 | 0.8741 | +2.51 % | 55.2 | 14/16 | 155024 | 0.778 | 0.0000 | -0.575 | 0.0018 |
| RGB + MSR + C | 0.8657 ± 0.0040 | -0.0025 [-0.0044, -0.0005] | 0.7959 | 0.9782 | 0.1343 | 0.8785 | 0.0127 | 0.8825 | +3.09 % | 47.5 | 15/16 | 155024 | 0.777 | 0.0000 | -0.396 | 0.0250 |
| RGB + MSR + C + (1-C) | 0.8556 ± 0.0043 | -0.0136 [-0.0161, -0.0111] | 0.7792 | 0.9830 | 0.1090 | 0.8693 | 0.0137 | 0.8726 | +1.88 % | 57.5 | 12/16 | 155024 | 0.779 | 0.0000 | -0.627 | 0.0003 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| RGB | 16 | 0.135 / 1.086 / 1.924 | 0.97 | 0.006 |  |  |  | 20.8 |
| RGB + C (reference) | 16 | 0.049 / 1.141 / 1.794 | 4.50 | 0.000 |  |  |  | 21.9 |
| RGB + MSR | 16 | 0.077 / 1.125 / 1.803 | 16.22 | 0.000 |  |  |  | 21.3 |
| RGB + C + (1-C) | 16 | 0.003 / 1.249 / 1.730 | 4.60 | 0.000 |  |  |  | 20.7 |
| RGB + MSR + C | 16 | 0.026 / 1.128 / 1.701 | 20.03 | 0.000 |  |  |  | 20.8 |
| RGB + MSR + C + (1-C) | 16 | 0.014 / 1.158 / 1.625 | 20.10 | 0.000 |  |  |  | 20.8 |

Source files: `D1/meta.json`, `D1/per_image.csv`, `D1/seed_means.csv`, `D1/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: RGB + C (reference); written: 2026-12-13 20:08

## D2 -- Definition of the chroma axis

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm. Each chroma definition has its own oracle targets.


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

Source files: `D2/meta.json`, `D2/per_image.csv`, `D2/seed_means.csv`, `D2/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Leading eigenvector of (a*, b*) (reference); written: 2026-12-13 20:43

## D3 -- Colour space for the chroma cue

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 21:03. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **CIELAB (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Oklab | 0.8689 ± 0.0034 | -0.0000 [-0.0023, 0.0021] | 0.7988 | 0.9813 | 0.1405 | 0.8809 | 0.0120 | 0.8837 | +3.46 % | 43.3 | 16/16 | 155024 | 0.778 | 0.0237 | 0.082 | 0.7186 |
| CIELUV | 0.8697 ± 0.0031 | +0.0009 [-0.0014, 0.0031] | 0.8011 | 0.9783 | 0.1461 | 0.8817 | 0.0119 | 0.8850 | +3.57 % | 45.8 | 15/16 | 155024 | 0.775 | 0.0171 | 0.091 | 0.5623 |
| YCbCr (linear, cheap) | 0.8682 ± 0.0031 | +0.0001 [-0.0023, 0.0024] | 0.8002 | 0.9784 | 0.1434 | 0.8797 | 0.0116 | 0.8828 | +3.38 % | 42.0 | 15/16 | 155024 | 0.778 | 0.2082 | -0.041 | 0.6418 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| CIELAB (reference) | 16 | 0.049 / 1.141 / 1.794 | 5.03 | 0.000 |  |  |  | 21.9 |
| Oklab | 16 | 0.040 / 1.165 / 1.799 | 7.19 | 0.000 |  |  |  | 21.0 |
| CIELUV | 16 | 0.056 / 1.114 / 1.774 | 5.75 | 0.000 |  |  |  | 21.0 |
| YCbCr (linear, cheap) | 16 | 0.041 / 1.074 / 1.772 | 1.64 | 0.000 |  |  |  | 20.8 |

Source files: `D3/meta.json`, `D3/per_image.csv`, `D3/seed_means.csv`, `D3/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: CIELAB (reference); written: 2026-12-13 21:03

## D4 -- Cue normalisation

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm. Fixed range: projection mapped from [-150, 150] to [0, 1].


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

Source files: `D4/meta.json`, `D4/per_image.csv`, `D4/seed_means.csv`, `D4/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Per-image min-max (reference); written: 2026-12-13 21:17

## D5 -- Weight constraint

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm. Out-of-range pixels measured before clipping.


_Written by ablate.py on 13 Dec 2026 21:31. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Simplex (convex) (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Non-negative, no sum-to-one (+ rescale) | 0.8479 ± 0.0021 | -0.0212 [-0.0265, -0.0161] | 0.8344 | 0.9106 | 0.1802 | 0.8678 | 0.0198 | 0.8897 | +0.98 % | 25.1 | 16/16 | 155024 | 0.783 | 0.2786 | -0.035 | 0.0001 |
| Affine (negative weights allowed, sum-to-one, clipped) | 0.8905 ± 0.0025 | +0.0221 [0.0190, 0.0252] | 0.8468 | 0.9605 | 0.1513 | 0.9032 | 0.0127 | 0.9109 | +6.05 % | 38.9 | 15/16 | 155024 | 0.782 | 0.0000 | 0.646 | 0.0001 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Simplex (convex) (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Non-negative, no sum-to-one (+ rescale) | 16 | 0.018 / 1.083 / 1.736 |  | 0.000 |  |  |  | 21.3 |
| Affine (negative weights allowed, sum-to-one, clipped) | 16 | 0.184 / 1.906 / 4.298 |  | 4.643 |  |  |  | 20.9 |

Source files: `D5/meta.json`, `D5/per_image.csv`, `D5/seed_means.csv`, `D5/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Simplex (convex) (reference); written: 2026-12-13 21:31

## D6 -- Oracle search

**Protocol.** Every development image; dense simplex grid (step 0.05, 1,771 weightings) as truth.


_oracle_study.py, 13 Dec 2026 22:34; 1670 development images, 256x256, full metric; cues R,G,B,CHROMA; every search keeps BT.709 if it scores higher. Agreement = within 0.002 E of the grid optimum. Time = one worker process, one thread._

| Oracle | Mean oracle E (± sd) | Time / image (s) | Agreement with grid (%) | Mean shortfall vs grid | p vs grid (Holm) | r |
|---|---|---|---|---|---|---|
| Dirichlet 150 + 50 hill-climb (used for the targets) | 0.8829 ± 0.0811 | 0.19 | 41.4 | 0.0049 | 8.3e-247 | -0.948 |
| Dirichlet 500 | 0.8799 ± 0.0830 | 0.37 | 26.6 | 0.0079 | 4.1e-266 | -0.986 |
| Dirichlet 2000 | 0.8830 ± 0.0811 | 1.46 | 40.4 | 0.0048 | 1.6e-263 | -0.981 |
| Dirichlet 2000 + 50 hill-climb | 0.8850 ± 0.0797 | 1.54 | 58.9 | 0.0028 | 1.3e-231 | -0.918 |
| Dense simplex grid, step 0.05 (reference truth) | 0.8878 ± 0.0775 | 2.79 | 100.0 | 0.0000 | — | — |

Source files: `D6/per_image.csv`, `D6/table.csv`

## D7 -- Screening metric used to score prototypes

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 19:31. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **tau 5..40, 2500 pairs (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| tau 5..40, 10 000 pairs | 0.8696 ± 0.0038 | +0.0010 [-0.0006, 0.0027] | 0.8023 | 0.9764 | 0.1542 | 0.8806 | 0.0110 | 0.8845 | +3.56 % | 46.0 | 15/16 | 155024 | 0.777 | 0.9593 | 0.002 | 1.0000 |
| tau 1..40, 2500 pairs | 0.8683 ± 0.0025 | -0.0003 [-0.0018, 0.0012] | 0.8013 | 0.9752 | 0.1571 | 0.8806 | 0.0123 | 0.8845 | +3.40 % | 45.6 | 16/16 | 155024 | 0.777 | 0.1880 | -0.083 | 0.7629 |
| Full metric | 0.8692 ± 0.0035 | +0.0005 [-0.0013, 0.0024] | 0.8019 | 0.9762 | 0.1560 | 0.8806 | 0.0114 | 0.8845 | +3.51 % | 43.3 | 15/16 | 155024 | 0.776 | 0.6406 | -0.044 | 1.0000 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| tau 5..40, 2500 pairs (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  | 15.9 | 21.9 |
| tau 5..40, 10 000 pairs | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 | 0.986 | 83.5 | 17.2 | 20.9 |
| tau 1..40, 2500 pairs | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 | 0.990 | 88.0 | 21.6 | 21.0 |
| Full metric | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 | 1.000 | 100.0 | 24.3 | 21.0 |

Source files: `D7/meta.json`, `D7/per_image.csv`, `D7/seed_means.csv`, `D7/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: tau 5..40, 2500 pairs (reference); written: 2026-12-13 19:31

## D8 -- Codebook size K (also S3: oracle / ceiling / realized per K)

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 16:56. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K = 4 | 0.8616 ± 0.0039 | -0.0072 [-0.0094, -0.0050] | 0.7863 | 0.9864 | 0.0927 | 0.8666 | 0.0050 | 0.8845 | +2.60 % | 72.5 | 4/4 | 154244 | 0.777 | 0.0000 | -0.525 | 0.0125 |
| K = 8 | 0.8666 ± 0.0031 | -0.0025 [-0.0047, -0.0004] | 0.7969 | 0.9799 | 0.1345 | 0.8762 | 0.0096 | 0.8845 | +3.19 % | 58.7 | 8/8 | 154504 | 0.779 | 0.0000 | -0.347 | 0.0477 |
| K = 12 | 0.8668 ± 0.0044 | -0.0010 [-0.0030, 0.0010] | 0.7966 | 0.9800 | 0.1425 | 0.8792 | 0.0124 | 0.8845 | +3.22 % | 50.1 | 12/12 | 154764 | 0.775 | 0.0000 | -0.256 | 0.2314 |
| **K = 16 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| K = 24 | 0.8701 ± 0.0037 | +0.0014 [-0.0009, 0.0036] | 0.8028 | 0.9777 | 0.1509 | 0.8827 | 0.0125 | 0.8845 | +3.62 % | 37.6 | 22/24 | 155544 | 0.779 | 0.0000 | 0.208 | 1.0000 |
| K = 32 | 0.8695 ± 0.0034 | +0.0003 [-0.0019, 0.0024] | 0.8018 | 0.9782 | 0.1519 | 0.8836 | 0.0141 | 0.8845 | +3.54 % | 32.0 | 27/32 | 156064 | 0.779 | 0.0000 | 0.274 | 1.0000 |
| K = 64 | 0.8706 ± 0.0046 | +0.0021 [0.0001, 0.0041] | 0.8033 | 0.9786 | 0.1579 | 0.8851 | 0.0144 | 0.8845 | +3.68 % | 21.9 | 44/64 | 158144 | 0.779 | 0.0000 | 0.339 | 1.0000 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| K = 4 | 4 | 0.069 / 1.217 / 1.364 |  | 0.000 |  |  |  | 22.0 |
| K = 8 | 8 | 0.135 / 1.338 / 1.631 |  | 0.000 |  |  |  | 20.4 |
| K = 12 | 12 | 0.057 / 1.242 / 1.772 |  | 0.000 |  |  |  | 20.4 |
| K = 16 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| K = 24 | 24 | 0.044 / 1.162 / 1.827 |  | 0.000 |  |  |  | 20.6 |
| K = 32 | 32 | 0.047 / 1.186 / 1.883 |  | 0.000 |  |  |  | 20.7 |
| K = 64 | 64 | 0.008 / 1.083 / 1.908 |  | 0.000 |  |  |  | 20.5 |

Source files: `D8/meta.json`, `D8/per_image.csv`, `D8/seed_means.csv`, `D8/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: K = 16 (reference); written: 2026-12-13 16:56

## D9 -- Codebook construction method

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 17:37. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **k-means + BT.709 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| k-medoids + BT.709 | 0.8714 ± 0.0031 | +0.0030 [0.0008, 0.0052] | 0.8051 | 0.9762 | 0.1578 | 0.8831 | 0.0116 | 0.8845 | +3.77 % | 41.0 | 15/16 | 155024 | 0.776 | 0.0000 | 0.382 | 0.0352 |
| GMM means + BT.709 | 0.8684 ± 0.0050 | +0.0001 [-0.0020, 0.0022] | 0.8007 | 0.9775 | 0.1523 | 0.8823 | 0.0139 | 0.8845 | +3.41 % | 42.2 | 15/16 | 155024 | 0.781 | 0.0000 | 0.267 | 0.6626 |
| E-weighted greedy coverage | 0.8740 ± 0.0032 | +0.0056 [0.0034, 0.0079] | 0.8095 | 0.9757 | 0.1581 | 0.8856 | 0.0116 | 0.8845 | +4.08 % | 42.1 | 16/16 | 155024 | 0.777 | 0.0000 | 0.502 | 0.0037 |
| Uniform simplex grid, 16 points | 0.8652 ± 0.0039 | -0.0036 [-0.0061, -0.0011] | 0.7947 | 0.9805 | 0.1576 | 0.8776 | 0.0124 | 0.8845 | +3.03 % | 58.7 | 13/16 | 155024 | 0.776 | 0.0000 | -0.159 | 0.0206 |
| Lu et al. 66-point RGB grid | 0.8747 ± 0.0040 | +0.0064 [0.0043, 0.0086] | 0.8092 | 0.9784 | 0.1420 | 0.8848 | 0.0101 | 0.8845 | +4.16 % | 27.9 | 50/66 | 158274 | 0.777 | 0.0000 | 0.547 | 0.0061 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| k-means + BT.709 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| k-medoids + BT.709 | 16 | 0.000 / 1.192 / 1.894 |  | 0.000 |  |  |  | 20.9 |
| GMM means + BT.709 | 16 | 0.051 / 1.168 / 1.849 |  | 0.000 |  |  |  | 20.7 |
| E-weighted greedy coverage | 16 | 0.063 / 1.142 / 1.978 |  | 0.000 |  |  |  | 20.8 |
| Uniform simplex grid, 16 points | 16 | 0.570 / 1.049 / 2.000 |  | 0.000 |  |  |  | 20.7 |
| Lu et al. 66-point RGB grid | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  | 20.7 |

Source files: `D9/meta.json`, `D9/per_image.csv`, `D9/seed_means.csv`, `D9/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: k-means + BT.709 (reference); written: 2026-12-13 17:37

## D10 -- BT.709 prototype and prototype distinctness

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 17:48. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **K = 16 with BT.709 as P0 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| K = 16 without forced BT.709 | 0.8695 ± 0.0041 | +0.0012 [-0.0006, 0.0030] | 0.8005 | 0.9789 | 0.1486 | 0.8811 | 0.0116 | 0.8845 | +3.54 % | 43.2 | 15/16 | 155024 | 0.781 | 0.9757 | -0.001 | 0.8567 |
| K = 15: prototype nearest BT.709 removed | 0.8680 ± 0.0046 | -0.0004 [-0.0024, 0.0016] | 0.8001 | 0.9772 | 0.1536 | 0.8805 | 0.0126 | 0.8845 | +3.36 % | 46.8 | 14/15 | 154959 | 0.779 | 0.4058 | -0.054 | 0.8567 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| K = 16 with BT.709 as P0 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| K = 16 without forced BT.709 | 16 | 0.288 / 1.191 / 1.813 |  | 0.000 |  |  |  | 21.3 |
| K = 15: prototype nearest BT.709 removed | 15 | 0.274 / 1.156 / 1.794 |  | 0.000 |  |  |  | 21.6 |

Source files: `D10/meta.json`, `D10/per_image.csv`, `D10/seed_means.csv`, `D10/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: K = 16 with BT.709 as P0 (reference); written: 2026-12-13 17:48

## D11 -- Target distribution

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 17:56. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Soft, T = 0.005 | 0.8672 ± 0.0034 | -0.0011 [-0.0031, 0.0009] | 0.7971 | 0.9798 | 0.1498 | 0.8806 | 0.0134 | 0.8845 | +3.27 % | 45.8 | 16/16 | 155024 | 0.780 | 0.1501 | -0.076 | 0.3669 |
| Soft, T = 0.01 | 0.8683 ± 0.0026 | -0.0002 [-0.0019, 0.0014] | 0.7992 | 0.9792 | 0.1488 | 0.8806 | 0.0123 | 0.8845 | +3.40 % | 46.4 | 15/16 | 155024 | 0.779 | 0.7293 | 0.015 | 0.4728 |
| **Soft, T = 0.02 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Soft, T = 0.05 | 0.8679 ± 0.0024 | -0.0002 [-0.0022, 0.0018] | 0.7999 | 0.9773 | 0.1543 | 0.8806 | 0.0127 | 0.8845 | +3.36 % | 41.4 | 16/16 | 155024 | 0.782 | 0.0006 | -0.160 | 0.4728 |
| Soft, T = 0.1 | 0.8678 ± 0.0031 | +0.0001 [-0.0017, 0.0020] | 0.7992 | 0.9768 | 0.1448 | 0.8806 | 0.0128 | 0.8845 | +3.34 % | 39.1 | 16/16 | 155024 | 0.779 | 0.0001 | -0.171 | 0.4728 |
| Hard (one-hot arg-max) | 0.8653 ± 0.0039 | -0.0032 [-0.0059, -0.0006] | 0.7944 | 0.9802 | 0.1476 | 0.8806 | 0.0153 | 0.8845 | +3.04 % | 42.3 | 16/16 | 155024 | 0.789 | 0.0000 | -0.203 | 0.1100 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Soft, T = 0.005 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.3 |
| Soft, T = 0.01 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.1 |
| Soft, T = 0.02 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Soft, T = 0.05 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.0 |
| Soft, T = 0.1 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.6 |
| Hard (one-hot arg-max) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.3 |

Source files: `D11/meta.json`, `D11/per_image.csv`, `D11/seed_means.csv`, `D11/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Soft, T = 0.02 (reference); written: 2026-12-13 17:56

## D12 -- Loss

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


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

Source files: `D12/meta.json`, `D12/per_image.csv`, `D12/seed_means.csv`, `D12/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: KL to soft targets (reference); written: 2026-12-13 18:00

## D13 -- Selection vs regression

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 18:08. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BT.709 (fixed) | 0.8398 ± 0.0036 | -0.0290 [-0.0326, -0.0254] | 0.7526 | 0.9950 | 0.0217 | 0.8806 | 0.0408 | 0.8845 | -0.00 % | 12.3 | 1/16 |  |  | 0.0000 | -0.671 | 0.0000 |
| Best single global weighting | 0.8448 ± 0.0033 | -0.0242 [-0.0278, -0.0206] | 0.7678 | 0.9824 | 0.0927 | 0.8806 | 0.0358 | 0.8845 | +0.60 % | 10.0 | 1/16 |  |  | 0.0000 | -0.679 | 0.0001 |
| Regression, unconstrained | 0.8483 ± 0.0089 | -0.0204 [-0.0239, -0.0169] | 0.7730 | 0.9842 | 0.1193 | 0.8806 | 0.0323 | 0.8845 | +1.02 % |  | 0/16 | 154244 | 0.781 | 0.0000 | -0.510 | 0.0127 |
| Regression, simplex-projected | 0.8478 ± 0.0062 | -0.0208 [-0.0243, -0.0175] | 0.7700 | 0.9869 | 0.1155 | 0.8806 | 0.0328 | 0.8845 | +0.95 % |  | 0/16 | 154244 | 0.780 | 0.0000 | -0.602 | 0.0127 |
| Regression, softmax-parameterised | 0.8567 ± 0.0067 | -0.0117 [-0.0148, -0.0088] | 0.7828 | 0.9851 | 0.1168 | 0.8806 | 0.0239 | 0.8845 | +2.02 % |  | 0/16 | 154244 | 0.777 | 0.0000 | -0.365 | 0.0127 |
| Exhaustive scoring of all K (quick metric) | 0.8798 ± 0.0026 | +0.0114 [0.0095, 0.0134] | 0.8114 | 0.9830 | 0.1514 | 0.8806 | 0.0008 | 0.8845 | +4.77 % | 81.3 | 16/16 |  |  | 0.0000 | 0.917 | 0.0001 |
| **Selection (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| BT.709 (fixed) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Best single global weighting | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Regression, unconstrained | 16 | 0.049 / 1.141 / 1.794 |  | 0.541 |  |  |  | 21.2 |
| Regression, simplex-projected | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.1 |
| Regression, softmax-parameterised | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.6 |
| Exhaustive scoring of all K (quick metric) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Selection (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |

Source files: `D13/meta.json`, `D13/per_image.csv`, `D13/seed_means.csv`, `D13/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Selection (reference); written: 2026-12-13 18:08

## D14 -- Selector family

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm. Selector ms: one thumbnail, CPU, one thread. Histogram arms' selector ms include computing the histogram from the thumbnail (measured when the table is written). Pretrained arms (MobileNetV3-Small, ShuffleNetV2 x0.5, ResNet-18) start from torchvision's ImageNet weights and are fine-tuned with the reference recipe; histogram arms use 8x8x8 RGB bins + channel means/sds; the last arm uses no learning (Lu et al.'s energy, as in D23).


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

Source files: `D14/meta.json`, `D14/per_image.csv`, `D14/seed_means.csv`, `D14/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: ViT (reference); written: 2026-12-14 01:22

## D15 -- ViT architecture

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 18:44. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **depth 3, width 64, heads 4, patch 16 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| depth 2 | 0.8649 ± 0.0025 | -0.0036 [-0.0061, -0.0012] | 0.7963 | 0.9770 | 0.1548 | 0.8806 | 0.0157 | 0.8845 | +3.00 % | 40.6 | 16/16 | 121552 | 0.579 | 0.0000 | -0.234 | 0.0520 |
| depth 4 | 0.8677 ± 0.0046 | -0.0015 [-0.0036, 0.0006] | 0.7996 | 0.9770 | 0.1504 | 0.8806 | 0.0129 | 0.8845 | +3.33 % | 45.8 | 16/16 | 188496 | 0.982 | 1.0000 | -0.015 | 1.0000 |
| width 32 | 0.8686 ± 0.0033 | +0.0004 [-0.0013, 0.0022] | 0.8005 | 0.9782 | 0.1492 | 0.8806 | 0.0120 | 0.8845 | +3.44 % | 42.8 | 16/16 | 52944 | 0.680 | 0.0625 | -0.102 | 1.0000 |
| width 96 | 0.8691 ± 0.0035 | +0.0004 [-0.0015, 0.0022] | 0.8003 | 0.9789 | 0.1499 | 0.8806 | 0.0115 | 0.8845 | +3.49 % | 47.3 | 16/16 | 306256 | 0.966 | 0.0398 | 0.116 | 1.0000 |
| heads 2 | 0.8654 ± 0.0031 | -0.0029 [-0.0050, -0.0008] | 0.7970 | 0.9771 | 0.1577 | 0.8806 | 0.0152 | 0.8845 | +3.06 % | 44.4 | 16/16 | 155024 | 0.683 | 0.0036 | -0.144 | 0.0283 |
| heads 8 | 0.8689 ± 0.0041 | +0.0002 [-0.0020, 0.0023] | 0.8011 | 0.9773 | 0.1509 | 0.8806 | 0.0117 | 0.8845 | +3.47 % | 46.3 | 15/16 | 155024 | 1.010 | 1.0000 | 0.028 | 1.0000 |
| patch 8 | 0.8697 ± 0.0025 | +0.0012 [-0.0009, 0.0034] | 0.8011 | 0.9779 | 0.1446 | 0.8806 | 0.0109 | 0.8845 | +3.57 % | 47.4 | 16/16 | 130448 | 2.353 | 0.1940 | 0.076 | 1.0000 |
| patch 32 | 0.8656 ± 0.0039 | -0.0029 [-0.0049, -0.0009] | 0.7953 | 0.9787 | 0.1511 | 0.8806 | 0.0150 | 0.8845 | +3.08 % | 40.1 | 14/16 | 299408 | 0.876 | 0.0000 | -0.285 | 0.2673 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| depth 3, width 64, heads 4, patch 16 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| depth 2 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 16.8 |
| depth 4 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 26.6 |
| width 32 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.2 |
| width 96 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.9 |
| heads 2 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.8 |
| heads 8 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.2 |
| patch 8 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 28.4 |
| patch 32 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.6 |

Source files: `D15/meta.json`, `D15/per_image.csv`, `D15/seed_means.csv`, `D15/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: depth 3, width 64, heads 4, patch 16 (reference); written: 2026-12-13 18:44

## D16 -- Thumbnail resolution

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 18:51. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 px | 0.8653 ± 0.0024 | -0.0034 [-0.0059, -0.0010] | 0.7959 | 0.9785 | 0.1482 | 0.8806 | 0.0153 | 0.8845 | +3.04 % | 39.1 | 16/16 | 151952 | 0.488 | 0.0000 | -0.245 | 0.0119 |
| 96 px | 0.8666 ± 0.0035 | -0.0014 [-0.0035, 0.0008] | 0.7973 | 0.9783 | 0.1491 | 0.8806 | 0.0140 | 0.8845 | +3.20 % | 43.3 | 16/16 | 153232 | 0.605 | 0.0224 | -0.105 | 0.0608 |
| **128 px (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| 160 px | 0.8697 ± 0.0031 | +0.0007 [-0.0014, 0.0029] | 0.8018 | 0.9781 | 0.1477 | 0.8806 | 0.0109 | 0.8845 | +3.57 % | 46.5 | 16/16 | 157328 | 1.030 | 0.0224 | 0.114 | 0.4015 |
| 224 px | 0.8708 ± 0.0029 | +0.0022 [0.0001, 0.0041] | 0.8024 | 0.9789 | 0.1465 | 0.8806 | 0.0098 | 0.8845 | +3.70 % | 50.9 | 16/16 | 163472 | 1.836 | 0.0000 | 0.206 | 0.0608 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| 64 px | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.3 |
| 96 px | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.4 |
| 128 px (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| 160 px | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.3 |
| 224 px | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 22.7 |

Source files: `D16/meta.json`, `D16/per_image.csv`, `D16/seed_means.csv`, `D16/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: 128 px (reference); written: 2026-12-13 18:51

## D17 -- Training hyperparameters

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 19:05. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **lr 3e-4, 60 epochs, batch 16, no aug (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| lr 1e-4 | 0.8681 ± 0.0023 | -0.0004 [-0.0025, 0.0016] | 0.7998 | 0.9779 | 0.1455 | 0.8806 | 0.0125 | 0.8845 | +3.37 % | 42.1 | 14/16 | 155024 | 0.784 | 0.0662 | -0.106 | 0.8330 |
| lr 1e-3 | 0.8693 ± 0.0047 | +0.0008 [-0.0013, 0.0030] | 0.7997 | 0.9789 | 0.1464 | 0.8806 | 0.0113 | 0.8845 | +3.52 % | 45.9 | 16/16 | 155024 | 0.782 | 1.0000 | 0.031 | 1.0000 |
| 30 epochs | 0.8663 ± 0.0056 | -0.0020 [-0.0037, -0.0002] | 0.7966 | 0.9782 | 0.1465 | 0.8806 | 0.0143 | 0.8845 | +3.16 % | 41.1 | 16/16 | 155024 | 0.782 | 0.0015 | -0.162 | 0.8330 |
| 120 epochs | 0.8704 ± 0.0032 | +0.0015 [0.0002, 0.0030] | 0.8004 | 0.9805 | 0.1434 | 0.8806 | 0.0102 | 0.8845 | +3.64 % | 44.3 | 16/16 | 155024 | 0.784 | 1.0000 | 0.010 | 0.8330 |
| batch 8 | 0.8687 ± 0.0026 | -0.0000 [-0.0021, 0.0019] | 0.7990 | 0.9797 | 0.1430 | 0.8806 | 0.0119 | 0.8845 | +3.45 % | 45.3 | 15/16 | 155024 | 0.782 | 1.0000 | 0.030 | 1.0000 |
| batch 32 | 0.8671 ± 0.0029 | -0.0014 [-0.0034, 0.0006] | 0.8003 | 0.9756 | 0.1536 | 0.8806 | 0.0135 | 0.8845 | +3.26 % | 45.1 | 15/16 | 155024 | 0.774 | 1.0000 | -0.034 | 0.2241 |
| flip augmentation | 0.8692 ± 0.0037 | +0.0006 [-0.0015, 0.0027] | 0.8026 | 0.9757 | 0.1554 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 48.2 | 16/16 | 155024 | 0.777 | 0.1319 | 0.097 | 1.0000 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| lr 3e-4, 60 epochs, batch 16, no aug (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| lr 1e-4 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.0 |
| lr 1e-3 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.6 |
| 30 epochs | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 10.3 |
| 120 epochs | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 41.3 |
| batch 8 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 40.0 |
| batch 32 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 11.0 |
| flip augmentation | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.8 |

Source files: `D17/meta.json`, `D17/per_image.csv`, `D17/seed_means.csv`, `D17/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: lr 3e-4, 60 epochs, batch 16, no aug (reference); written: 2026-12-13 19:05

## D18 -- Inference rule

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 19:11. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Hard arg-max (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Top-2 softmax-weighted blend | 0.8647 ± 0.0032 | -0.0042 [-0.0059, -0.0026] | 0.7946 | 0.9811 | 0.1292 | 0.8806 | 0.0159 | 0.8845 | +2.97 % | 44.7 | 16/16 | 155024 | 0.785 | 0.0000 | -0.249 | 0.0109 |
| Full softmax-weighted blend | 0.8577 ± 0.0038 | -0.0113 [-0.0133, -0.0095] | 0.7804 | 0.9883 | 0.0907 | 0.8806 | 0.0229 | 0.8845 | +2.13 % | 44.7 | 16/16 | 155024 | 0.779 | 0.0000 | -0.646 | 0.0016 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Hard arg-max (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Top-2 softmax-weighted blend | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.9 |
| Full softmax-weighted blend | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 20.9 |

Source files: `D18/meta.json`, `D18/per_image.csv`, `D18/seed_means.csv`, `D18/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Hard arg-max (reference); written: 2026-12-13 19:11

## D19 -- Temporal smoothing

**Protocol.** Fixed demo clip, frozen model.


_video_runtime.py; 924 frames of demo_clip_640.mp4 at 256 px wide; frozen model; E = full metric per frame. Added ms = median time of the smoothing step alone. Written 16 Dec 2026 21:11._

| smoothing | frames | switches_per_100 | mean_E_per_frame | added_ms | visible_flicker |
|---|---|---|---|---|---|
| None (reference) | 924 | 1.95 | 0.9294 | 0.0048 | judge by eye (live_demo.py --smooth ... --record) |
| EMA on Lu's energies (alpha = 0.5) | 924 | 1.083 | 0.9294 | 0.0075 | judge by eye (live_demo.py --smooth ... --record) |
| EMA on Lu's energies (alpha = 0.8) | 924 | 0.6501 | 0.9295 | 0.0075 | judge by eye (live_demo.py --smooth ... --record) |
| Hysteresis (switch only if the new winner leads by > 10 % of the frame's score range) | 924 | 0 | 0.9297 | 0.0106 | judge by eye (live_demo.py --smooth ... --record) |

Source files: `D19/table.csv`

## D19S -- Temporal smoothing on a clip with scene changes (Phase C)

**Protocol.** Synthetic clip of 16 scenes from development images (make_scene_clip.py) and the demo clip; frozen model; margins fixed before the run.


_video_runtime.py; frozen model at 256 px wide; E = full metric per frame. 'Inside scenes' leaves out each change and the 15 frames after it. 'Followed' = the rule's choice equals the unsmoothed choice of the same frame. The scene clip is synthetic (make_scene_clip.py: development images, pan and zoom, added noise and exposure drift). Scene clip: 960 frames, 15 scene changes; the winner leads the runner-up by 0.111 (median) while a frame's scores span 67.3 (median). Demo clip: 924 frames, 0 scene changes; the winner leads the runner-up by 0.832 (median) while a frame's scores span 56.1 (median). Recorded clip: 2637 frames, 26 scene changes; the winner leads the runner-up by 0.0415 (median) while a frame's scores span 42.9 (median). Written 28 Dec 2026 06:34._

| clip | smoothing | switches_per_100_frames | switches_inside_scenes_per_100 | mean_E | changes_that_need_a_new_choice | frames_until_followed_median | frames_until_followed_max | never_followed | E_change_in_the_first_half_second |
|---|---|---|---|---|---|---|---|---|---|
| Scene clip | None (reference) | 19.19 | 18.26 | 0.8767 | 15 | 0 | 0 | 0 | 0 |
| Scene clip | EMA, alpha = 0.5 | 12.93 | 9.565 | 0.8763 | 15 | 2 | 7 | 0 | -0.0003301 |
| Scene clip | EMA, alpha = 0.8 | 8.863 | 5.797 | 0.8741 | 15 | 6 | 19 | 0 | 0.0001474 |
| Scene clip | Hysteresis, lead > 10 % of the frame's score range (D19's rule) | 0.7299 | 0.1449 | 0.8643 | 15 | 0 | 42 | 9 | 0.004428 |
| Scene clip | Hysteresis, lead > 0.025 | 12.41 | 10.58 | 0.877 | 15 | 0 | 1 | 0 | 0.0002957 |
| Scene clip | Hysteresis, lead > 0.05 | 10.22 | 8.551 | 0.8769 | 15 | 0 | 0 | 0 | 6.213e-05 |
| Scene clip | Hysteresis, lead > 0.1 | 7.925 | 6.522 | 0.8767 | 15 | 0 | 0 | 0 | 9.913e-05 |
| Demo clip | None (reference) | 1.95 | 1.948 | 0.9294 |  |  |  |  |  |
| Demo clip | EMA, alpha = 0.5 | 1.083 | 1.082 | 0.9294 |  |  |  |  |  |
| Demo clip | EMA, alpha = 0.8 | 0.6501 | 0.6494 | 0.9295 |  |  |  |  |  |
| Demo clip | Hysteresis, lead > 10 % of the frame's score range (D19's rule) | 0 | 0 | 0.9297 |  |  |  |  |  |
| Demo clip | Hysteresis, lead > 0.025 | 0.8667 | 0.8658 | 0.9294 |  |  |  |  |  |
| Demo clip | Hysteresis, lead > 0.05 | 0.8667 | 0.8658 | 0.9294 |  |  |  |  |  |
| Demo clip | Hysteresis, lead > 0.1 | 0.6501 | 0.6494 | 0.9295 |  |  |  |  |  |
| Recorded clip | None (reference) | 17.6 | 9.972 | 0.8923 | 26 | 0 | 0 | 0 | 0 |
| Recorded clip | EMA, alpha = 0.5 | 12.71 | 6.667 | 0.8949 | 25 | 1 | 11 | 0 | 0.007769 |
| Recorded clip | EMA, alpha = 0.8 | 8.346 | 3.305 | 0.8935 | 25 | 2 | 19 | 2 | 0.00279 |
| Recorded clip | Hysteresis, lead > 10 % of the frame's score range (D19's rule) | 0.569 | 0.2849 | 0.8602 | 25 | 2 | 75 | 11 | -0.04129 |
| Recorded clip | Hysteresis, lead > 0.025 | 9.105 | 3.761 | 0.8923 | 25 | 0 | 12 | 0 | 0.004102 |
| Recorded clip | Hysteresis, lead > 0.05 | 7.436 | 3.02 | 0.8924 | 25 | 0 | 12 | 0 | -0.0001944 |
| Recorded clip | Hysteresis, lead > 0.1 | 5.501 | 2.165 | 0.8891 | 25 | 0 | 13 | 3 | -0.003606 |

Source files: `D19S/facts.csv`, `D19S/table.csv`

## D21 -- Cue arithmetic float32 vs float64 (quality side of D21; timing in bench_pipeline)

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm.


_Written by ablate.py on 13 Dec 2026 19:13. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **float64 (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| float32 | 0.8691 ± 0.0027 | -0.0001 [-0.0005, 0.0001] | 0.8010 | 0.9780 | 0.1491 | 0.8806 | 0.0115 | 0.8845 | +3.49 % | 45.0 | 16/16 | 155024 | 0.775 | 0.9525 | 0.009 | 0.3611 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| float64 (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| float32 | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.2 |

Source files: `D21q/meta.json`, `D21q/per_image.csv`, `D21q/seed_means.csv`, `D21q/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: float64 (reference); written: 2026-12-13 19:13

## D22 -- Selector runtime and precision

**Protocol.** Frozen selector.


_video_runtime.py; nothing measured. Written 16 Dec 2026 21:11._

| runtime | note |
|---|---|
| not applicable | the frozen method selects with Lu's energy: there is no neural network to convert (ONNX / FP16 / INT8); its selection time is in S7 and the timing tables |

Source files: `D22/table.csv`

## D20 -- Resolution of the chroma cue's statistics

**Protocol.** Native-resolution development images; REF's chosen prototype per image and seed, so only the chroma cue changes; axis and range estimated at native resolution (deployed), from a 256x256 copy or from the 128x128 thumbnail, then applied at native resolution; metrics at native resolution.


_d20_cue_resolution.py, 14 Dec 2026 02:18; 1265 development images at native resolution (2085 image-seed rows: REF's held-out rows, seeds [0, 1, 2, 3, 4]); REF's chosen prototype per image and seed, so only the chroma cue differs; E, CCPR, CCFR with tau 1-40 and 4000 pairs, CCPR-iso dL* <= 2, at native resolution. Chroma ms: median of 20 calls, one thread, first 8 DIV2K development images (3.0 MP on average)._

| Arm | Realized E (native) | dE vs native [95 % CI] | CCPR | CCFR | CCPR-iso | BT.709 E | Gain vs BT.709 | Axis sign flipped (% images) | Chroma px outside [0,1] before clip (%) | Chroma-cue ms (native, 1 thread) | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Native resolution (reference: the deployed pipeline)** | 0.8709 ± 0.0031 | — | 0.8023 | 0.9796 | 0.1501 | 0.8461 | +2.92 % | 0.0 | 0.000 | 203.15 | — | — | — |
| Statistics from a 256x256 copy | 0.8722 ± 0.0031 | +0.0014 [0.0008, 0.0021] | 0.8041 | 0.9788 | 0.1523 | 0.8461 | +3.08 % | 0.0 | 0.229 | 203.95 | 2.6e-18 | 0.335 | 0.009 |
| Statistics from the 128x128 thumbnail | 0.8726 ± 0.0030 | +0.0019 [0.0010, 0.0028] | 0.8053 | 0.9779 | 0.1534 | 0.8461 | +3.12 % | 0.3 | 2.309 | 199.01 | 1.3e-22 | 0.331 | 0.009 |

Native resolution means: UC Merced 256x256, AID 600x600, DIV2K about 2K wide (each image as stored). The 256 and 128 copies are square (cv2 INTER_AREA), like the selector's thumbnail.


Source files: `D20/meta.json`, `D20/per_image.csv`, `D20/seed_means.csv`, `D20/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Native resolution (reference: the deployed pipeline); written: 2026-12-14 02:18

## A2 -- Interactions found in Phase A: cue bank x weight constraint x selection rule (post-hoc)

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm. Post-hoc: designed after Phase A's one-factor tables (D1, D5, D23) and run on the development pool only, before anything was frozen; the test sets were not touched. Affine = weights sum to 1, negative allowed, fused grey clipped to [0, 1]; 'rescaled' = min-max stretched instead of clipped.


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

Source files: `A2/meta.json`, `A2/per_image.csv`, `A2/seed_means.csv`, `A2/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: RGB + C, convex, learned ViT (reference); written: 2026-12-14 02:10

## A3 -- Checks on A2's best arm before the freeze: codebook size, energy on the shown grey, clipping cap (post-hoc)

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm. Post-hoc: designed after A2, development pool only, before the freeze; the test sets were not touched. Every arm selects with Lu's energy (brief) and needs no training. 'Energy on the clipped grey' scores each candidate on the grey that is shown (clipped to [0, 1]) instead of on the unclipped weighted sum; 'cap x %' excludes candidates whose share of sampled pixels outside [0, 1] exceeds x (values fixed before the run).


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

Source files: `A3/meta.json`, `A3/per_image.csv`, `A3/seed_means.csv`, `A3/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: RGB + C, affine, K = 64, Lu's energy (A2's best) (reference); written: 2026-12-14 05:07

## D20F -- Resolution of the chroma cue's statistics, with the selection re-run (A2's best arm)

**Protocol.** Native-resolution development images; A2's best arm (RGB + C, affine, K = 64, Lu's energy); for each chroma variant Lu's energy re-selects among the seed's codebook, so the changed cue reaches selection and fusion; metrics at native resolution.


_d20_cue_resolution.py, 14 Dec 2026 05:15; 1265 development images at native resolution (2085 image-seed rows: the held-out rows of A2, seeds [0, 1, 2, 3, 4]); A2's arm 'RGB + C, affine, K = 64, Lu's energy (brief)': Lu's energy re-selects among the seed's codebook with each chroma variant, so the changed cue reaches selection and fusion; E, CCPR, CCFR with tau 1-40 and 4000 pairs, CCPR-iso dL* <= 2, at native resolution. Chroma ms: median of 20 calls, one thread, first 8 DIV2K development images (3.0 MP on average)._

| Arm | Realized E (native) | dE vs native [95 % CI] | CCPR | CCFR | CCPR-iso | BT.709 E | Gain vs BT.709 | Axis sign flipped (% images) | Chroma px outside [0,1] before clip (%) | Chroma-cue ms (native, 1 thread) | Grey px clipped (%) | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Native resolution (reference: the deployed pipeline)** | 0.9023 ± 0.0031 | — | 0.8605 | 0.9646 | 0.1509 | 0.8461 | +6.63 % | 0.0 | 0.000 | 201.70 | 4.680 | — | — | — |
| Statistics from a 256x256 copy | 0.9023 ± 0.0027 | +0.0001 [-0.0004, 0.0006] | 0.8601 | 0.9649 | 0.1511 | 0.8461 | +6.63 % | 0.0 | 0.229 | 202.62 | 4.708 | 0.084 | -0.065 | 1.000 |
| Statistics from the 128x128 thumbnail | 0.9021 ± 0.0030 | -0.0000 [-0.0006, 0.0006] | 0.8592 | 0.9654 | 0.1515 | 0.8461 | +6.61 % | 0.3 | 2.309 | 197.38 | 4.630 | 0.002 | -0.107 | 1.000 |

Native resolution means: UC Merced 256x256, AID 600x600, DIV2K about 2K wide (each image as stored). The 256 and 128 copies are square (cv2 INTER_AREA), like the selector's thumbnail.


Source files: `D20F/meta.json`, `D20F/per_image.csv`, `D20F/seed_means.csv`, `D20F/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Native resolution (reference: the deployed pipeline); written: 2026-12-14 05:15

## D23 -- Candidate set x selection rule (Lu et al.'s real-time method)

**Protocol.** Development pool: 1,670 images (UC Merced 20 per class, AID 15 per class, DIV2K 800 training images), none of them a test image (pixel-hash check against the 299 test images). Each seed holds out 25 % of every source (stratified, re-drawn per seed, identical for every arm). Images at 256x256. Codebook fitted on the seed's training images only; selector trained on the deployed thumbnail (128 px, OpenCV INTER_AREA). Metrics on held-out images: E-score, CCPR, CCFR with tau 1-40 and 4000 pixel pairs (seed 0); CCPR-iso with dL* <= 2 and 200,000 pairs. Ceiling = best prototype of the arm's codebook per image; oracle = best searched weighting (never below BT.709). Statistics: mean +- sd over 5 seeds; per image (mean over the seeds in which it was held out) Wilcoxon signed-rank vs the reference arm with Holm correction within the table, matched-pairs rank-biserial r and 95 % bootstrap CI; per seed paired t-test with Holm. Lu's energy (lu_rt.py) picks among the candidates with no training: code form = the circulating implementation (RGB distance / 1.41, random + neighbour pairs, pairs below 0.05 dropped, sigma 0.05), brief form = the Technical Brief's text (CIELab distance / 100, 64^2 random pairs, sigma 0.05 from the code). Selector ms for Lu's energy = pairs + energy over all candidates on one 256-px image (the cue maps are shared with fusion).


_Written by ablate.py on 13 Dec 2026 19:14. Held-out 25 % of the development pool per seed, 256x256, full metric (tau 1-40, 4000 pairs); CCPR-iso: dL* <= 2. Mean +- sd over seeds. p (image) = Wilcoxon on per-image E (mean over seeds) vs the reference, Holm within this table; r = rank-biserial; p (seed) = paired t on seed means, Holm._

| Arm | Realized E | dE vs ref [95 % CI] | CCPR | CCFR | CCPR-iso | Ceiling E | Gap | Oracle E | Gain vs BT.709 | Top-1 % | Prototypes used | Params | Selector ms | p (image, Holm) | r | p (seed, Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Our codebook (K = 16, RGB + C) + learned ViT (reference)** | 0.8692 ± 0.0027 | — | 0.8010 | 0.9781 | 0.1499 | 0.8806 | 0.0114 | 0.8845 | +3.50 % | 44.7 | 16/16 | 155024 | 0.779 | — | — | — |
| Our codebook + Lu's energy (code form) | 0.8637 ± 0.0025 | -0.0055 [-0.0078, -0.0031] | 0.7977 | 0.9757 | 0.1020 | 0.8806 | 0.0169 | 0.8845 | +2.85 % | 25.2 | 15/16 |  | 1.185 | 0.0000 | -0.376 | 0.0002 |
| Our codebook + Lu's energy (brief's text) | 0.8753 ± 0.0025 | +0.0068 [0.0048, 0.0089] | 0.8052 | 0.9847 | 0.1273 | 0.8806 | 0.0053 | 0.8845 | +4.23 % | 54.8 | 16/16 |  | 1.303 | 0.0000 | 0.370 | 0.0024 |
| Lu's 66-point RGB grid + learned ViT | 0.8747 ± 0.0040 | +0.0064 [0.0043, 0.0086] | 0.8092 | 0.9784 | 0.1420 | 0.8848 | 0.0101 | 0.8845 | +4.16 % | 27.9 | 50/66 | 158274 | 0.777 | 0.0000 | 0.547 | 0.0030 |
| Lu's 66-point RGB grid + Lu's energy (code form) = Lu RT | 0.8664 ± 0.0026 | -0.0028 [-0.0053, -0.0003] | 0.8052 | 0.9711 | 0.1047 | 0.8848 | 0.0185 | 0.8845 | +3.17 % | 6.9 | 61/66 |  | 3.564 | 0.0000 | -0.144 | 0.0030 |
| Lu's 66-point RGB grid + Lu's energy (brief's text) | 0.8803 ± 0.0028 | +0.0115 [0.0094, 0.0137] | 0.8150 | 0.9813 | 0.1237 | 0.8848 | 0.0046 | 0.8845 | +4.82 % | 35.2 | 59/66 |  | 3.226 | 0.0000 | 0.726 | 0.0001 |

Same images and seeds in every row (paired). BT.709 E and the oracle E come from the oracle targets; ceiling = best prototype of the arm's own codebook per image.

| Arm | K | min / median / max pairwise L1 | Cue-bank ms (1 thread, 256 px) | Out-of-range px % (before clipping) | Screen: rank corr. with full | Screen: top-1 agreement % | Screen ms (16 prototypes) | Training s (GPU) |
|---|---|---|---|---|---|---|---|---|
| Our codebook (K = 16, RGB + C) + learned ViT (reference) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  | 21.9 |
| Our codebook + Lu's energy (code form) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Our codebook + Lu's energy (brief's text) | 16 | 0.049 / 1.141 / 1.794 |  | 0.000 |  |  |  |  |
| Lu's 66-point RGB grid + learned ViT | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  | 20.7 |
| Lu's 66-point RGB grid + Lu's energy (code form) = Lu RT | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  |  |
| Lu's 66-point RGB grid + Lu's energy (brief's text) | 66 | 0.200 / 0.800 / 2.000 |  | 0.000 |  |  |  |  |

Source files: `D23/meta.json`, `D23/per_image.csv`, `D23/seed_means.csv`, `D23/table.csv`

Seeds: [0, 1, 2, 3, 4]; reference arm: Our codebook (K = 16, RGB + C) + learned ViT (reference); written: 2026-12-13 19:14

## G1 -- Leave-one-source-out

**Protocol.** Codebook and selector rebuilt from two sources; scored on every image of the third; 5 seeds.


_generalize.py, 13 Dec 2026 21:50; seeds [0, 1, 2, 3, 4]; 256x256, full metric. Out-of-source E = mean over seeds per image, then over images. In-source vs out-of-source is paired on the images that were held out in the usual split._

| Held-out source (n) | Trained on | BT.709 E | Best single E | Realized E out-of-source (± sd seeds) | Realized E in-source (paired) | Drop (in - out) [p] | Ceiling E | Oracle E | Share of oracle gain kept | p vs BT.709 (Holm) | r | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| UCM (420) | AID+DIV2K | 0.8665 | 0.8656 | 0.8722 ± 0.0044 | 0.8783 (n=322) | +0.0080 [8.3e-12] | 0.8919 | 0.8974 | 18.2 % | 0.201 | 0.072 | NO |
| AID (450) | UCM+DIV2K | 0.8186 | 0.8358 | 0.8474 ± 0.0039 | 0.8577 (n=332) | +0.0061 [1.5e-08] | 0.8666 | 0.8720 | 54.0 % | 6.2e-35 | 0.676 | yes |
| DIV2K (800) | UCM+AID | 0.8342 | 0.8317 | 0.8499 ± 0.0027 | 0.8676 (n=611) | +0.0171 [1.7e-39] | 0.8727 | 0.8814 | 33.2 % | 1.5e-28 | 0.455 | yes |

Source files: `G1/table.csv`

## G2 -- Per-dataset gap to the oracle

**Protocol.** Development rows from the in-source runs; test rows after freezing (test oracle for analysis only).


_generalize.py, 16 Dec 2026 21:10; 256x256, full metric; oracle = max(search, BT.709)._

| Dataset (n) | BT.709 E | Realized E | Ceiling E (codebook) | Oracle E | Quantization gap (oracle - ceiling) | Selection gap (ceiling - realized) | Share of oracle gain kept | Top-1 = best prototype (%) |
|---|---|---|---|---|---|---|---|---|
| UCM (dev held-out) (322) | 0.8652 | 0.9093 | 0.9158 | 0.9166 | 0.0008 | 0.0064 | 85.9 % | 36.6 |
| AID (dev held-out) (332) | 0.8204 | 0.8930 | 0.9018 | 0.9010 | -0.0008 | 0.0088 | 90.1 % | 33.9 |
| DIV2K (dev held-out) (611) | 0.8349 | 0.9022 | 0.9114 | 0.9119 | 0.0005 | 0.0093 | 87.4 % | 16.4 |
| Color250 (test, 256 px, analysis only) (250) | 0.7721 | 0.8759 | 0.9000 | 0.9021 | 0.0021 | 0.0241 | 79.9 % | 18.7 |
| Cadik (test, 256 px, analysis only) (25) | 0.6810 | 0.8778 | 0.8933 | 0.8973 | 0.0040 | 0.0154 | 91.0 % | 16.8 |
| Kodak-24 (test, 256 px, analysis only) (24) | 0.7886 | 0.8809 | 0.8919 | 0.8969 | 0.0050 | 0.0110 | 85.2 % | 27.5 |

Kruskal-Wallis across the three development sources (share of gain per image): H = 36.92, p = 9.6e-09.
A Friedman test was planned; the datasets hold different images, so the independent-groups version (Kruskal-Wallis) is the valid one.

Source files: `G2/table.csv`

## S1 -- Non-concavity of E

**Protocol.** Every development image.


_theory_stats.py, 13 Dec 2026 22:43; 1670 development images, 256x256, full metric; 300 random weightings + hill-climbing from the 10 best; maxima merged within L1 0.2; epsilon = 0.002._

| Quantity (over dev pool) | Value |
|---|---|
| Images with >= 2 separated local maxima within epsilon = 0.002 of best (%) | 53.0 |
| Images with >= 2 separated local maxima at all (%) | 99.2 |
| Mean L1 distance between the two best separated maxima | 0.377 |
| Mean valley depth: E(best) - E(midpoint of the two maxima) | 0.0063 |
| Images where E(midpoint) < E(both maxima) (%) | 6.9 |

By source (% with >= 2 maxima within epsilon): UCM 64.8, AID 50.4, DIV2K 48.2

Landscape figures (2-D slice through the two best maxima): landscape_0340.png, landscape_0054.png, landscape_baseballdiamond76.png, landscape_0544.png

Source files: `S1/landscape_0054.csv`, `S1/landscape_0054.png`, `S1/landscape_0340.csv`, `S1/landscape_0340.png`, `S1/landscape_0544.csv`, `S1/landscape_0544.png`, `S1/landscape_baseballdiamond76.csv`, `S1/landscape_baseballdiamond76.png`, `S1/per_image.csv`, `S1/table.csv`

## S2 -- Quantisation bound

**Protocol.** Every development image; REF held-out rows.


_theory_stats.py, 13 Dec 2026 22:43; local Lipschitz constant of E in L1 per image = 95th percentile of |dE|/||dw||_1 over 100 nearby pairs (1670 images); distances and gaps from the REF held-out rows (seeds [0, 1, 2, 3, 4], 2085 image-seed rows)._

| Quantity | Value |
|---|---|
| Empirical Lipschitz constant L of E w.r.t. L1 (median / 95th pct. over images) | 0.3781 / 0.8098 |
| Mean min_j ||w*_i - p_j||_1 at K = 16 | 0.1476 |
| Bound L x mean distance (median L / 95th-pct. L) | 0.0558 / 0.1195 |
| Observed oracle - ceiling gap | 0.0039 |

Source files: `S2/table.csv`

## R6 -- Rule for the choice of a variant (every arm against its table's best arm)

**Protocol.** Recomputed from each study's per_image.csv.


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


Source files: `R6/table.csv`

## Test sets + E1-E3 -- Comparison on the test sets; robustness of the evaluation

**Protocol.** Frozen model, native resolution, every test image once. Run by us: BT.709, BT.709 + stretch, cv2decolor (OpenCV's implementation of Lu et al. 2012), Lu RT in the code form and in the brief's text form (our reimplementation, lu_rt.py, checked against a line-by-line port of the public C++ code); released outputs as shipped with Color250 and Cadik. GPEP/COPD and DeColorful-Net (three expert styles, no style picked on results): the authors' official code run by us (external_methods.py; added in Phase C without changing any earlier row). Pixel-identical images within a set (Color250: 4 pairs) count once in every statistical test; means use every image.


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

Source files: `TEST/E1.csv`, `TEST/E2.csv`, `TEST/E3.csv`, `TEST/E3_hist.csv`, `TEST/E3_hist.png`, `TEST/E3_per_image.csv`, `TEST/cd_Cadik.csv`, `TEST/cd_Cadik.png`, `TEST/cd_Color250.csv`, `TEST/cd_Color250.png`, `TEST/cd_Kodak-24.csv`, `TEST/cd_Kodak-24.png`, `TEST/duplicates_Color250.csv`, `TEST/method_sets.csv`, `TEST/pairwise_Cadik.csv`, `TEST/pairwise_Color250.csv`, `TEST/pairwise_Kodak-24.csv`, `TEST/per_image_Cadik.csv`, `TEST/per_image_Color250.csv`, `TEST/per_image_Kodak-24.csv`, `TEST/scoring_record.json`, `TEST/table_Cadik.csv`, `TEST/table_Color250.csv`, `TEST/table_Kodak-24.csv`, `TEST/unchanged.csv`

## E4 -- Metric validity against people (Cadik 2008)

**Protocol.** Cadik's 24 images x 7 released conversions; published paired-comparison scores of 119 subjects (accuracy and preference); image order established from the raw answers; Kendall tau per image between each metric and the human scores, mean with 95 % bootstrap CI, Wilcoxon vs 0 with Holm. Our method is not part of this study.


_e4_human.py, 16 Dec 2026 20:54; 24 images x 7 conversions; published paired-comparison scores (59 + 60 subjects in the raw data); metrics at native resolution, same code as evaluate_test.py._

## Accuracy (colour original shown)

| Metric | Mean Kendall tau [95 % CI] | Mean Spearman rho | p (Holm) | Best conversion agrees (% of images) | Pooled tau-a | Images |
|---|---|---|---|---|---|---|
| E (tau 1-40) | 0.194 [0.044, 0.341] | 0.274 | 0.067 | 4.2 | 0.194 | 24 |
| CCPR (tau 1-40) | 0.183 [0.032, 0.325] | 0.251 | 0.067 | 12.5 | 0.183 | 24 |
| CCPR-iso (dL* <= 2) | -0.218 [-0.401, -0.024] | -0.256 | 0.067 | 8.3 | -0.218 | 24 |
| CCFR (tau 1-40) (suppl.) | 0.179 [0.082, 0.270] | 0.241 | 0.013 | 8.3 | 0.179 | 24 |
| E (tau 1-15) (suppl.) | 0.250 [0.119, 0.373] | 0.321 | 0.013 | 12.5 | 0.250 | 24 |
| E (tau 5-40) (suppl.) | 0.198 [0.048, 0.345] | 0.280 | 0.062 | 4.2 | 0.198 | 24 |
| NIQE (sign flipped) (suppl.) | 0.032 [-0.075, 0.143] | 0.045 | 1.000 | 8.3 | 0.032 | 24 |
| BRISQUE (sign flipped) (suppl.) | 0.036 [-0.095, 0.171] | 0.073 | 1.000 | 8.3 | 0.036 | 24 |

Holm correction within this experiment: over E, CCPR and CCPR-iso (the main metrics), and separately over the supplementary rows.

## Preference (no reference)

| Metric | Mean Kendall tau [95 % CI] | Mean Spearman rho | p (Holm) | Best conversion agrees (% of images) | Pooled tau-a | Images |
|---|---|---|---|---|---|---|
| E (tau 1-40) | 0.198 [0.071, 0.325] | 0.277 | 0.032 | 16.7 | 0.198 | 24 |
| CCPR (tau 1-40) | 0.163 [0.032, 0.294] | 0.234 | 0.083 | 8.3 | 0.163 | 24 |
| CCPR-iso (dL* <= 2) | -0.159 [-0.325, 0.012] | -0.188 | 0.083 | 16.7 | -0.159 | 24 |
| CCFR (tau 1-40) (suppl.) | 0.247 [0.121, 0.374] | 0.308 | 0.015 | 12.5 | 0.246 | 24 |
| E (tau 1-15) (suppl.) | 0.214 [0.095, 0.329] | 0.308 | 0.021 | 12.5 | 0.214 | 24 |
| E (tau 5-40) (suppl.) | 0.202 [0.075, 0.329] | 0.278 | 0.032 | 16.7 | 0.202 | 24 |
| NIQE (sign flipped) (suppl.) | 0.052 [-0.060, 0.163] | 0.058 | 0.526 | 4.2 | 0.052 | 24 |
| BRISQUE (sign flipped) (suppl.) | 0.079 [-0.056, 0.214] | 0.116 | 0.526 | 4.2 | 0.079 | 24 |

Holm correction within this experiment: over E, CCPR and CCPR-iso (the main metrics), and separately over the supplementary rows.

Reference: Kendall tau between the two human experiments, mean over images 0.734 [0.651, 0.810].
Published rows matched to images from the raw answers: lowest r = 0.9995, highest r of any other row = 0.9761 (mapping.csv).
Incomplete answer files (kept; unanswered pairs add nothing): no_ref-preference/04/kodim03_pairs.csv (14 of 21 pairs unanswered).


Source files: `E4/human_scores.csv`, `E4/mapping.csv`, `E4/meta.json`, `E4/metric_scores.csv`, `E4/per_image_tau.csv`, `E4/table.csv`

written: 2026-12-16 20:54

## Recognition -- Test accuracy of two classifiers

**Protocol.** Test accuracy at the best-validation epoch; 5 seeds; frozen decolorizer. p over seeds: paired t; p per picture: Wilcoxon on each test picture's share of seeds classified correctly .


_downstream.py, 26 Dec 2026 01:30. Test accuracy (%) at the best-validation epoch, mean ± sd over seeds; delta = Proposed - other (percentage points); p = paired t over seeds, Holm over this table; p per picture = Wilcoxon on each test picture's share of seeds classified correctly, Holm over this table._

| Dataset | Classifier | RGB (colour ref.) | BT.709 | cv2decolor | Lu RT | Proposed | delta vs BT.709 | p over seeds (Holm) | p per picture (Holm) | delta vs cv2decolor | p over seeds (Holm) | p per picture (Holm) | delta vs Lu RT (code) | p over seeds (Holm) | p per picture (Holm) | Seeds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| UCM | MobileNetV3-Large | 95.94 ± 1.18 | 95.81 ± 1.44 | 94.92 ± 0.81 | 96.06 ± 0.76 | 96.06 ± 1.45 | +0.25 | 1.000 | 1.000 | +1.14 | 1.000 | 0.430 | +0.00 | 1.000 | 1.000 | 5 |
| UCM | ResNet-18 | 94.92 ± 1.08 | 92.76 ± 2.13 | 93.08 ± 1.22 | 91.56 ± 2.44 | 92.89 ± 1.39 | +0.13 | 1.000 | 1.000 | -0.19 | 1.000 | 1.000 | +1.33 | 1.000 | 0.540 | 5 |
| AID | MobileNetV3-Large | 94.46 ± 0.57 | 92.40 ± 0.55 | 91.40 ± 0.89 | 92.36 ± 0.81 | 91.73 ± 0.37 | -0.67 | 0.714 | 0.165 | +0.33 | 1.000 | 1.000 | -0.63 | 1.000 | 0.165 | 5 |
| AID | ResNet-18 | 91.33 ± 0.98 | 89.24 ± 1.10 | 87.83 ± 0.97 | 88.22 ± 0.72 | 88.44 ± 0.96 | -0.80 | 1.000 | 0.308 | +0.61 | 1.000 | 1.000 | +0.23 | 1.000 | 1.000 | 5 |
| Flowers102 | MobileNetV3-Large | 85.24 ± 0.73 | 75.16 ± 1.78 | 72.72 ± 2.11 | 74.55 ± 2.72 | 65.87 ± 2.13 | -9.29 | 0.015 | 6.2e-111 | -6.85 | 0.082 | 1.1e-64 | -8.67 | 0.078 | 1.2e-100 | 5 |
| Flowers102 | ResNet-18 | 83.48 ± 1.01 | 75.90 ± 1.90 | 73.40 ± 1.98 | 74.91 ± 2.28 | 63.24 ± 1.32 | -12.66 | 0.002 | 6.4e-197 | -10.16 | 0.013 | 2.4e-134 | -11.67 | 0.001 | 2.5e-166 | 5 |

Source files: `DOWNSTREAM/table.csv`

## Recognition, diagnostics -- Why Flowers-102 loses accuracy (post hoc, Phase C)

**Protocol.** Post hoc: designed after Phase B's test accuracies were known. Same pictures, splits, classifiers, seeds and training as the main recognition runs. The fixed-prototype arms test whether it is the change of weights from picture to picture that costs accuracy; names ending in -10 are trained on 10 pictures per class, as Flowers-102 is. RGB-only variant = the frozen lite file; fixed prototype = the frozen method's most frequent choice on the dataset's training pictures, used for every picture.


_downstream_posthoc.py, 26 Dec 2026 05:20. Test accuracy (%) at the best-validation epoch, mean ± sd over seeds; deltas in percentage points (arm minus other); p over seeds = paired t; p per picture = Wilcoxon on each test picture's share of seeds classified correctly; each kind of p Holm-corrected over this table. A name ending in -10 = trained on 10 pictures per class, same validation and test pictures. Designed after Phase B's result was known: it explains that result and changes nothing in the method._

| Dataset | Training pictures | Classifier | Arm | Accuracy | Frozen method | BT.709 | Arm - frozen | p over seeds | p per picture | Arm - BT.709 | p over seeds | p per picture | Seeds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Flowers102 | 1020 | MobileNetV3-Large | RGB-only variant | 66.70 ± 1.52 | 65.87 | 75.16 | +0.83 | 1.000 | 1.000 | -8.46 | 0.115 | 8.1e-95 | 5 |
| Flowers102 | 1020 | MobileNetV3-Large | One fixed prototype (R, G, B + chroma cue) | 69.44 ± 2.10 | 65.87 | 75.16 | +3.56 | 1.000 | 1.8e-16 | -5.73 | 0.311 | 6.7e-41 | 5 |
| Flowers102 | 1020 | MobileNetV3-Large | One fixed prototype (R, G, B) | 73.26 ± 2.00 | 65.87 | 75.16 | +7.39 | 0.061 | 6.7e-77 | -1.90 | 1.000 | 8.7e-06 | 5 |
| Flowers102 | 1020 | MobileNetV3-Large | Lu RT (brief text) | 73.66 ± 1.46 | 65.87 | 75.16 | +7.79 | 0.100 | 2.6e-83 | -1.50 | 1.000 | 1.1e-04 | 5 |
| Flowers102 | 1020 | ResNet-18 | RGB-only variant | 67.03 ± 2.38 | 63.24 | 75.90 | +3.79 | 0.171 | 4.8e-23 | -8.87 | 0.180 | 2.4e-105 | 5 |
| Flowers102 | 1020 | ResNet-18 | One fixed prototype (R, G, B + chroma cue) | 67.74 ± 2.34 | 63.24 | 75.90 | +4.50 | 0.443 | 6.0e-26 | -8.16 | 0.045 | 3.6e-76 | 5 |
| Flowers102 | 1020 | ResNet-18 | One fixed prototype (R, G, B) | 73.62 ± 1.96 | 63.24 | 75.90 | +10.38 | 0.079 | 7.3e-135 | -2.28 | 1.000 | 1.8e-07 | 5 |
| Flowers102 | 1020 | ResNet-18 | Lu RT (brief text) | 73.07 ± 2.81 | 63.24 | 75.90 | +9.83 | 0.053 | 1.1e-131 | -2.83 | 1.000 | 7.0e-16 | 5 |
| UCM | 1470 | MobileNetV3-Large | RGB-only variant | 94.86 ± 0.85 | 96.06 | 95.81 | -1.21 | 1.000 | 1.000 | -0.95 | 1.000 | 1.000 | 5 |
| UCM | 1470 | MobileNetV3-Large | One fixed prototype (R, G, B + chroma cue) | 95.81 ± 0.82 | 96.06 | 95.81 | -0.25 | 1.000 | 1.000 | +0.00 | 1.000 | 1.000 | 5 |
| UCM | 1470 | MobileNetV3-Large | One fixed prototype (R, G, B) | 95.75 ± 1.41 | 96.06 | 95.81 | -0.32 | 1.000 | 1.000 | -0.06 | 1.000 | 1.000 | 5 |
| UCM | 1470 | MobileNetV3-Large | Lu RT (brief text) | 95.49 ± 1.72 | 96.06 | 95.81 | -0.57 | 1.000 | 1.000 | -0.32 | 1.000 | 1.000 | 5 |
| UCM | 1470 | ResNet-18 | RGB-only variant | 92.76 ± 1.84 | 92.89 | 92.76 | -0.13 | 1.000 | 1.000 | +0.00 | 1.000 | 1.000 | 5 |
| UCM | 1470 | ResNet-18 | One fixed prototype (R, G, B + chroma cue) | 93.08 ± 1.59 | 92.89 | 92.76 | +0.19 | 1.000 | 1.000 | +0.32 | 1.000 | 1.000 | 5 |
| UCM | 1470 | ResNet-18 | One fixed prototype (R, G, B) | 93.46 ± 1.69 | 92.89 | 92.76 | +0.57 | 1.000 | 1.000 | +0.70 | 1.000 | 1.000 | 5 |
| UCM | 1470 | ResNet-18 | Lu RT (brief text) | 92.70 ± 2.19 | 92.89 | 92.76 | -0.19 | 1.000 | 1.000 | -0.06 | 1.000 | 1.000 | 5 |
| AID | 6996 | MobileNetV3-Large | RGB-only variant | 90.80 ± 0.42 | 91.73 | 92.40 | -0.93 | 1.000 | 1.000 | -1.60 | 0.212 | 9.4e-05 | 5 |
| AID | 6996 | MobileNetV3-Large | One fixed prototype (R, G, B + chroma cue) | 90.68 ± 0.90 | 91.73 | 92.40 | -1.05 | 1.000 | 1.000 | -1.72 | 1.000 | 0.003 | 5 |
| AID | 6996 | MobileNetV3-Large | One fixed prototype (R, G, B) | 91.93 ± 1.17 | 91.73 | 92.40 | +0.20 | 1.000 | 1.000 | -0.47 | 1.000 | 1.000 | 5 |
| AID | 6996 | MobileNetV3-Large | Lu RT (brief text) | 92.60 ± 1.13 | 91.73 | 92.40 | +0.87 | 1.000 | 0.438 | +0.20 | 1.000 | 1.000 | 5 |
| AID | 6996 | ResNet-18 | RGB-only variant | 88.44 ± 0.55 | 88.44 | 89.24 | -0.00 | 1.000 | 1.000 | -0.80 | 1.000 | 1.000 | 5 |
| AID | 6996 | ResNet-18 | One fixed prototype (R, G, B + chroma cue) | 88.34 ± 1.74 | 88.44 | 89.24 | -0.11 | 1.000 | 1.000 | -0.91 | 1.000 | 0.171 | 5 |
| AID | 6996 | ResNet-18 | One fixed prototype (R, G, B) | 88.16 ± 1.00 | 88.44 | 89.24 | -0.28 | 1.000 | 1.000 | -1.08 | 1.000 | 0.272 | 5 |
| AID | 6996 | ResNet-18 | Lu RT (brief text) | 88.46 ± 0.73 | 88.44 | 89.24 | +0.01 | 1.000 | 1.000 | -0.79 | 1.000 | 1.000 | 5 |
| UCM-10 | 210 | MobileNetV3-Large | Frozen method | 79.11 ± 2.18 | 79.11 | 76.95 | — | — | — | +2.16 | 1.000 | 0.411 | 5 |
| UCM-10 | 210 | MobileNetV3-Large | RGB-only variant | 79.43 ± 2.32 | 79.11 | 76.95 | +0.32 | 1.000 | 1.000 | +2.48 | 1.000 | 0.617 | 5 |
| UCM-10 | 210 | MobileNetV3-Large | One fixed prototype (R, G, B + chroma cue) | 79.56 ± 2.34 | 79.11 | 76.95 | +0.44 | 1.000 | 1.000 | +2.60 | 1.000 | 0.724 | 5 |
| UCM-10 | 210 | MobileNetV3-Large | One fixed prototype (R, G, B) | 79.94 ± 3.10 | 79.11 | 76.95 | +0.83 | 1.000 | 1.000 | +2.98 | 1.000 | 0.110 | 5 |
| UCM-10 | 210 | ResNet-18 | Frozen method | 76.00 ± 2.55 | 76.00 | 76.89 | — | — | — | -0.89 | 1.000 | 1.000 | 5 |
| UCM-10 | 210 | ResNet-18 | RGB-only variant | 77.78 ± 2.24 | 76.00 | 76.89 | +1.78 | 1.000 | 1.000 | +0.89 | 1.000 | 1.000 | 5 |
| UCM-10 | 210 | ResNet-18 | One fixed prototype (R, G, B + chroma cue) | 76.32 ± 1.34 | 76.00 | 76.89 | +0.32 | 1.000 | 1.000 | -0.57 | 1.000 | 1.000 | 5 |
| UCM-10 | 210 | ResNet-18 | One fixed prototype (R, G, B) | 77.21 ± 2.67 | 76.00 | 76.89 | +1.21 | 1.000 | 1.000 | +0.32 | 1.000 | 1.000 | 5 |
| AID-10 | 300 | MobileNetV3-Large | Frozen method | 68.19 ± 1.69 | 68.19 | 67.87 | — | — | — | +0.32 | 1.000 | 1.000 | 5 |
| AID-10 | 300 | MobileNetV3-Large | RGB-only variant | 68.71 ± 2.04 | 68.19 | 67.87 | +0.52 | 1.000 | 1.000 | +0.84 | 1.000 | 1.000 | 5 |
| AID-10 | 300 | MobileNetV3-Large | One fixed prototype (R, G, B + chroma cue) | 69.07 ± 1.48 | 68.19 | 67.87 | +0.88 | 1.000 | 1.000 | +1.20 | 1.000 | 0.113 | 5 |
| AID-10 | 300 | MobileNetV3-Large | One fixed prototype (R, G, B) | 68.44 ± 1.25 | 68.19 | 67.87 | +0.25 | 1.000 | 1.000 | +0.57 | 1.000 | 1.000 | 5 |
| AID-10 | 300 | ResNet-18 | Frozen method | 66.92 ± 1.87 | 66.92 | 66.92 | — | — | — | +0.00 | 1.000 | 1.000 | 5 |
| AID-10 | 300 | ResNet-18 | RGB-only variant | 65.71 ± 4.38 | 66.92 | 66.92 | -1.21 | 1.000 | 1.000 | -1.21 | 1.000 | 1.000 | 5 |
| AID-10 | 300 | ResNet-18 | One fixed prototype (R, G, B + chroma cue) | 65.75 ± 3.10 | 66.92 | 66.92 | -1.17 | 1.000 | 1.000 | -1.17 | 1.000 | 0.388 | 5 |
| AID-10 | 300 | ResNet-18 | One fixed prototype (R, G, B) | 65.03 ± 2.54 | 66.92 | 66.92 | -1.89 | 1.000 | 0.411 | -1.89 | 1.000 | 0.052 | 5 |

Fixed prototypes (the most frequent choice on the training pictures):

| Dataset | Split | Arm | Prototype | Chosen on (% of training pictures) | Prototypes used on them | Weights |
|---|---|---|---|---|---|---|
| Flowers102 | official | One fixed prototype (R, G, B + chroma cue) | 4 | 14.1 | 79 | -0.105 +0.067 -0.185 +1.223 |
| Flowers102 | official | One fixed prototype (R, G, B) | 87 | 4.1 | 95 | +0.959 -0.729 +0.770 |
| UCM | seed 0 | One fixed prototype (R, G, B + chroma cue) | 55 | 15.1 | 55 | +0.185 +1.283 -0.420 -0.048 |
| UCM | seed 0 | One fixed prototype (R, G, B) | 9 | 9.1 | 72 | +0.266 +1.126 -0.392 |
| UCM | seed 1 | One fixed prototype (R, G, B + chroma cue) | 55 | 15.2 | 55 | +0.185 +1.283 -0.420 -0.048 |
| UCM | seed 1 | One fixed prototype (R, G, B) | 9 | 8.4 | 72 | +0.266 +1.126 -0.392 |
| UCM | seed 2 | One fixed prototype (R, G, B + chroma cue) | 55 | 15.2 | 56 | +0.185 +1.283 -0.420 -0.048 |
| UCM | seed 2 | One fixed prototype (R, G, B) | 9 | 8.4 | 70 | +0.266 +1.126 -0.392 |
| UCM | seed 3 | One fixed prototype (R, G, B + chroma cue) | 55 | 15.4 | 54 | +0.185 +1.283 -0.420 -0.048 |
| UCM | seed 3 | One fixed prototype (R, G, B) | 9 | 8.0 | 71 | +0.266 +1.126 -0.392 |
| UCM | seed 4 | One fixed prototype (R, G, B + chroma cue) | 55 | 15.5 | 54 | +0.185 +1.283 -0.420 -0.048 |
| UCM | seed 4 | One fixed prototype (R, G, B) | 9 | 8.2 | 72 | +0.266 +1.126 -0.392 |
| AID | seed 0 | One fixed prototype (R, G, B + chroma cue) | 15 | 8.1 | 78 | +0.355 +1.001 -0.343 -0.013 |
| AID | seed 0 | One fixed prototype (R, G, B) | 47 | 5.2 | 88 | +0.579 +0.879 -0.458 |
| AID | seed 1 | One fixed prototype (R, G, B + chroma cue) | 15 | 8.2 | 80 | +0.355 +1.001 -0.343 -0.013 |
| AID | seed 1 | One fixed prototype (R, G, B) | 47 | 5.2 | 89 | +0.579 +0.879 -0.458 |
| AID | seed 2 | One fixed prototype (R, G, B + chroma cue) | 15 | 7.9 | 78 | +0.355 +1.001 -0.343 -0.013 |
| AID | seed 2 | One fixed prototype (R, G, B) | 47 | 4.9 | 89 | +0.579 +0.879 -0.458 |
| AID | seed 3 | One fixed prototype (R, G, B + chroma cue) | 15 | 8.2 | 81 | +0.355 +1.001 -0.343 -0.013 |
| AID | seed 3 | One fixed prototype (R, G, B) | 47 | 5.1 | 89 | +0.579 +0.879 -0.458 |
| AID | seed 4 | One fixed prototype (R, G, B + chroma cue) | 15 | 8.0 | 79 | +0.355 +1.001 -0.343 -0.013 |
| AID | seed 4 | One fixed prototype (R, G, B) | 47 | 5.1 | 88 | +0.579 +0.879 -0.458 |

Source files: `DOWNSTREAM_POSTHOC/choices.json`, `DOWNSTREAM_POSTHOC/table.csv`

## Pictures -- Qualitative figures, gallery, BRISQUE diagnostic (Phase C)

**Protocol.** Images chosen by a rule written before any picture was made (qualitative.py's header); ablation pictures redrawn from the stored picks and scored again.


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


Source files: `QUAL/ablation_picks.csv`, `QUAL/brisque_correlation.csv`, `QUAL/brisque_per_image.csv`, `QUAL/failures_picks.csv`, `QUAL/section6_picks.csv`

## Speed-up check -- The fast path gives the frozen method's outputs (Phase C)

**Protocol.** Same prototype and a grey difference of at most 1e-9 required on every development and test image, for all frozen files.


_equivalence.py, 26 Dec 2026 01:16. Rule: same prototype on every image and a grey difference of at most 1e-09. **PASSED** (48620 comparisons, 0 outside the rule)._

| Images | Images (n) | Frozen files | Comparisons | Different picks | Largest grey difference | 8-bit pixels that differ |
|---|---|---|---|---|---|---|
| Development images, 256 x 256 | 1670 | 10 | 16700 | 0 | 4.7e-14 | 0 |
| Development images, native resolution | 1670 | 10 | 16700 | 0 | 1.5e-13 | 0 |
| Color250 (test), native resolution | 250 | 10 | 2500 | 0 | 5.3e-14 | 0 |
| Color250 (test), 256 x 256 | 250 | 10 | 2500 | 0 | 3.4e-14 | 0 |
| Cadik (test), native resolution | 25 | 10 | 250 | 0 | 3.8e-14 | 0 |
| Cadik (test), 256 x 256 | 25 | 10 | 250 | 0 | 2.7e-14 | 0 |
| Kodak-24 (test), native resolution | 24 | 10 | 240 | 0 | 5.1e-15 | 0 |
| Kodak-24 (test), 256 x 256 | 24 | 10 | 240 | 0 | 4.3e-14 | 0 |
| demo_clip_640.mp4, 256 px wide | 924 | 10 | 9240 | 0 | 4.3e-15 | 0 |

Source files: `EQUIV/mismatches.csv`, `EQUIV/table.csv`

## G1F -- Leave-one-source-out, the frozen method (post hoc)

**Protocol.** G1's folds, images, seeds and pass condition with the frozen configuration; G1 itself ran on the reference model before the freeze.


_generalize.py, 28 Dec 2026 06:33; seeds [0, 1, 2, 3, 4]; 256x256, full metric. Out-of-source E = mean over seeds per image, then over images. In-source vs out-of-source is paired on the images that were held out in the usual split._

| Held-out source (n) | Trained on | BT.709 E | Best single E | Realized E out-of-source (± sd seeds) | Realized E in-source (paired) | Drop (in - out) [p] | Ceiling E | Oracle E | Share of oracle gain kept | p vs BT.709 (Holm) | r | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| UCM (420) | AID+DIV2K | 0.8665 | 0.8817 | 0.9095 ± 0.0012 | 0.9093 (n=322) | +0.0020 [1.0e-06] | 0.9169 | 0.9190 | 81.9 % | 4.4e-54 | 0.872 | yes |
| AID (450) | UCM+DIV2K | 0.8186 | 0.8595 | 0.8912 ± 0.0006 | 0.8930 (n=332) | +0.0012 [0.002] | 0.9003 | 0.8993 | 89.9 % | 2.1e-69 | 0.960 | yes |
| DIV2K (800) | UCM+AID | 0.8342 | 0.8545 | 0.8994 ± 0.0002 | 0.9022 (n=611) | +0.0009 [0.029] | 0.9076 | 0.9108 | 85.1 % | 2.6e-130 | 0.993 | yes |

Source files: `G1F/table.csv`

## Speed-up check, Lu RT -- Lu RT (brief) through the same fast code gives its own outputs

**Protocol.** Same rule as EQUIV. Only the timing table uses lu_rt_brief_fast; the test-set tables use lu_rt.py.


_equivalence.py, 28 Dec 2026 05:10. Rule: same prototype on every image and a grey difference of at most 1e-09. **PASSED** (3192 comparisons, 0 outside the rule)._

| Images | Images (n) | Frozen files | Comparisons | Different picks | Largest grey difference | 8-bit pixels that differ |
|---|---|---|---|---|---|---|
| Development images, 256 x 256 | 1670 | 1 | 1670 | 0 | 3.3e-16 | 1097531 |
| Color250 (test), native resolution | 250 | 1 | 250 | 0 | 3.3e-16 | 148374 |
| Color250 (test), 256 x 256 | 250 | 1 | 250 | 0 | 3.3e-16 | 72370 |
| Cadik (test), native resolution | 25 | 1 | 25 | 0 | 2.2e-16 | 1998 |
| Cadik (test), 256 x 256 | 25 | 1 | 25 | 0 | 2.2e-16 | 6757 |
| Kodak-24 (test), native resolution | 24 | 1 | 24 | 0 | 2.2e-16 | 32472 |
| Kodak-24 (test), 256 x 256 | 24 | 1 | 24 | 0 | 3.3e-16 | 5840 |
| demo_clip_640.mp4, 256 px wide | 924 | 1 | 924 | 0 | 2.2e-16 | 9763 |

Lu RT's weights are multiples of 0.1, so a grey value often lies exactly between two 8-bit levels; there the last bit of the arithmetic decides, which is why 8-bit pixels differ by one level although the greys agree to 1e-15.

Source files: `EQUIV_LU/mismatches.csv`, `EQUIV_LU/table.csv`

## Test-set diagnostics -- Clipped pixels; the method with at most 10 % clipped; photos shared by two test sets (post hoc)

**Protocol.** The deployed file (seed 0), as in the test-set tables; the other seeds as a range. The capped row is not the method.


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

Source files: `TESTDIAG/cap10.csv`, `TESTDIAG/cap10_per_image.csv`, `TESTDIAG/clipping.csv`, `TESTDIAG/clipping_per_image.csv`, `TESTDIAG/overlap.csv`

## S7 -- Efficiency profiling

**Protocol.** Frozen model, 256 px, one thread.


_video_runtime.py; frozen model 9ca29e074b74; 256x256 frames from data/Color250_rgb (8 images cycled), one CPU thread, median / p95 of 100 calls after 10 warm-up; peak memory by tracemalloc (numpy buffers); MACs counted analytically and approximately (per-pixel arithmetic; ViT exactly: patch embedding, attention, MLP, head; Lu's energy: CIELab of the sampled pixels, cue differences times prototypes, the energy per pair and prototype). Stages 1-3 are nested (each includes the one before). Written 16 Dec 2026 21:11._

| stage | MACs | peak_memory_MB | output_buffer_MB | t_med_ms | t_p95_ms | note | share_of_total_pct |
|---|---|---|---|---|---|---|---|
| Colour conversion (sRGB -> a*b*) | 1114112 | 6.489 |  | 3.804 | 4.218 | LUT gamma, 3x3 matrix, cube root, a*/b* | 36.69 |
| Chroma axis (covariance + eigenvector + projection) | 1572864 | 6.489 | 0.5243 | 4.236 | 4.677 | includes the conversion | 40.86 |
| Normalisation (full chroma cue) | 1769472 | 6.489 | 0.5243 | 4.334 | 4.646 | full chroma cue incl. min-max | 41.8 |
| Selection (Lu's energy over every prototype) | 4857856 | 6.723 | 0.000768 | 4.403 | 4.576 | 4096 pixel pairs x 96 prototypes | 42.46 |
| Cue bank (every cue the codebook uses) |  | 8.062 | 2.097 | 5.246 | 5.627 | R+G+B+CHROMA | 50.59 |
| Fusion | 262144 | 2.623 | 0.5243 | 0.3389 | 0.4516 | weighted sum + clip | 3.269 |
| Total (whole frame) |  | 8.821 | 0.5243 | 10.37 | 11.06 | cue bank + selection + fusion | 100 |

Source files: `S7/table.csv`

## Timing -- Latency per frame on the PC

**Protocol.** bench_pipeline.py: the first 8 Color250 images (by name) resized to each size, uint8 as a camera delivers them; 200 timed calls after 20 warm-up calls per method and size (size sweep: 50); one thread unless 'Threads' is 0 (library defaults); median and 95th percentile; plugged in, other programs closed. Lu RT = lu_rt.py (NumPy), cv2decolor = OpenCV (C++), ours = pipeline.py with the frozen file, original arithmetic; ours_fast / ours_lite_fast = the same outputs through fastpath.py (EQUIV); lu_rt_brief_fast = Lu RT (brief) through the same fastpath.py code, so that methods and not implementations are compared; gpep_copd, dcn_a = official code of other authors on the CPU; label pc-GPU = DeColorful-Net on the graphics card.


_Whole-frame ('total') rows of the newest bench CSV per device label and thread count, copied unchanged (per-stage rows are in the CSVs). Threads 1 = one thread; 0 = library defaults. Earlier sessions with the same label, kept but not shown: bench_pc-C-dcn_1t_20261226-0120.csv, bench_pc-C-sizes_1t_20261226-0118.csv, bench_pc-C_1t_20261226-0117.csv._

| File | Device label | Threads | Method | Size (px) | Median ms | p95 ms | FPS at median | Drift flag |
|---|---|---|---|---|---|---|---|---|
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | bt709 | 256 | 1.54 | 1.66 | 647.4 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | cv2decolor | 256 | 118.59 | 233.25 | 8.4 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt | 256 | 8.39 | 8.92 | 119.2 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt_brief | 256 | 7.09 | 7.72 | 141.1 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt_brief_fast | 256 | 2.32 | 3.47 | 430.5 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours | 256 | 20.35 | 20.91 | 49.1 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_fast | 256 | 5.86 | 8.18 | 170.8 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_lite | 256 | 11.62 | 12.46 | 86.1 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_lite_fast | 256 | 2.73 | 11.95 | 366.3 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | bt709 | 512 | 6.44 | 6.53 | 155.2 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | cv2decolor | 512 | 349.22 | 641.44 | 2.9 | THROTTLE? |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt | 512 | 12.78 | 13.25 | 78.3 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt_brief | 512 | 11.60 | 11.88 | 86.2 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt_brief_fast | 512 | 3.65 | 4.48 | 273.8 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours | 512 | 54.66 | 65.91 | 18.3 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_fast | 512 | 18.54 | 21.21 | 54.0 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_lite | 512 | 20.23 | 21.52 | 49.4 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_lite_fast | 512 | 4.03 | 12.92 | 248.3 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | bt709 | 1024 | 28.44 | 28.62 | 35.2 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | cv2decolor | 1024 | 610.50 | 913.23 | 1.6 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt | 1024 | 28.63 | 29.41 | 34.9 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt_brief | 1024 | 27.20 | 27.53 | 36.8 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | lu_rt_brief_fast | 1024 | 8.16 | 8.97 | 122.5 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours | 1024 | 188.06 | 211.23 | 5.3 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_fast | 1024 | 64.52 | 149.18 | 15.5 | THROTTLE? |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_lite | 1024 | 51.51 | 52.21 | 19.4 |  |
| bench_laptop-sizes_1t_20261228-0525.csv | laptop-sizes | 1 | ours_lite_fast | 1024 | 8.70 | 16.87 | 114.9 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | bt709 | 160 | 0.39 | 0.46 | 2541.6 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | cv2decolor | 160 | 64.43 | 111.60 | 15.5 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt | 160 | 7.52 | 8.23 | 133.0 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt_brief | 160 | 6.33 | 6.85 | 158.1 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt_brief_fast | 160 | 2.21 | 3.50 | 452.6 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours | 160 | 13.44 | 14.36 | 74.4 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_fast | 160 | 4.28 | 7.48 | 233.5 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_lite | 160 | 9.61 | 10.66 | 104.1 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_lite_fast | 160 | 3.33 | 12.39 | 299.9 | THROTTLE? |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | bt709 | 224 | 1.03 | 1.12 | 972.5 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | cv2decolor | 224 | 115.26 | 163.67 | 8.7 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt | 224 | 7.98 | 8.67 | 125.4 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt_brief | 224 | 6.68 | 7.00 | 149.7 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt_brief_fast | 224 | 2.49 | 4.13 | 402.4 | THROTTLE? |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours | 224 | 17.96 | 18.96 | 55.7 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_fast | 224 | 5.67 | 9.25 | 176.4 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_lite | 224 | 10.93 | 11.66 | 91.5 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_lite_fast | 224 | 3.40 | 12.03 | 293.9 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | bt709 | 256 | 1.48 | 1.59 | 674.4 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | cv2decolor | 256 | 118.62 | 234.13 | 8.4 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt | 256 | 7.88 | 8.46 | 126.9 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt_brief | 256 | 6.63 | 7.40 | 150.8 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | lu_rt_brief_fast | 256 | 2.59 | 3.78 | 386.1 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours | 256 | 19.85 | 21.14 | 50.4 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_fast | 256 | 6.41 | 8.15 | 156.0 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_lite | 256 | 11.78 | 12.58 | 84.9 |  |
| bench_laptop_0t_20261228-0528.csv | laptop | 0 | ours_lite_fast | 256 | 3.39 | 11.11 | 295.0 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | bt709 | 160 | 0.39 | 0.48 | 2536.1 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | cv2decolor | 160 | 63.90 | 111.65 | 15.6 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt | 160 | 7.44 | 7.96 | 134.3 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt_brief | 160 | 6.22 | 6.52 | 160.9 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt_brief_fast | 160 | 2.08 | 3.01 | 480.7 | THROTTLE? |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours | 160 | 12.13 | 12.85 | 82.5 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_fast | 160 | 3.77 | 7.66 | 265.5 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_lite | 160 | 9.22 | 10.00 | 108.4 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_lite_fast | 160 | 2.73 | 10.20 | 366.9 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | bt709 | 224 | 1.08 | 1.17 | 922.0 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | cv2decolor | 224 | 114.57 | 163.44 | 8.7 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt | 224 | 7.64 | 8.63 | 130.8 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt_brief | 224 | 6.42 | 6.76 | 155.9 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt_brief_fast | 224 | 2.18 | 3.16 | 459.7 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours | 224 | 16.62 | 17.23 | 60.2 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_fast | 224 | 5.10 | 7.66 | 196.0 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_lite | 224 | 10.86 | 11.60 | 92.1 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_lite_fast | 224 | 3.00 | 11.13 | 333.1 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | bt709 | 256 | 1.64 | 1.74 | 609.1 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | cv2decolor | 256 | 118.59 | 233.80 | 8.4 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt | 256 | 7.72 | 8.31 | 129.5 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt_brief | 256 | 6.58 | 6.96 | 152.0 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | lu_rt_brief_fast | 256 | 2.26 | 2.98 | 443.0 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours | 256 | 19.46 | 20.12 | 51.4 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_fast | 256 | 5.94 | 7.71 | 168.4 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_lite | 256 | 11.52 | 12.25 | 86.8 |  |
| bench_laptop_1t_20261228-0523.csv | laptop | 1 | ours_lite_fast | 256 | 3.00 | 11.46 | 333.7 | THROTTLE? |
| bench_pc-C-dcn_1t_20261228-0515.csv | pc-C-dcn | 1 | dcn_a | 256 | 2074.05 | 2376.05 | 0.5 |  |
| bench_pc-C-dcn_1t_20261228-0515.csv | pc-C-dcn | 1 | dcn_a | 512 | 2080.71 | 2096.18 | 0.5 |  |
| bench_pc-C-dcn_1t_20261228-0515.csv | pc-C-dcn | 1 | dcn_a | 1024 | 2130.19 | 2135.90 | 0.5 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | bt709 | 256 | 0.61 | 0.74 | 1651.9 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | cv2decolor | 256 | 67.05 | 129.95 | 14.9 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | lu_rt_brief | 256 | 3.31 | 3.56 | 302.5 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | lu_rt_brief_fast | 256 | 1.20 | 1.67 | 834.5 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | gpep_copd | 256 | 5.82 | 6.03 | 171.7 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours | 256 | 9.38 | 10.04 | 106.6 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_fast | 256 | 3.11 | 4.04 | 321.2 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_lite | 256 | 5.43 | 6.06 | 184.3 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_lite_fast | 256 | 1.52 | 2.97 | 658.0 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | bt709 | 512 | 2.64 | 2.72 | 378.7 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | cv2decolor | 512 | 191.87 | 349.03 | 5.2 | THROTTLE? |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | lu_rt_brief | 512 | 5.54 | 5.85 | 180.6 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | lu_rt_brief_fast | 512 | 2.00 | 2.41 | 501.2 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | gpep_copd | 512 | 34.09 | 34.67 | 29.3 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours | 512 | 25.88 | 26.36 | 38.6 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_fast | 512 | 9.13 | 9.97 | 109.5 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_lite | 512 | 8.59 | 9.22 | 116.4 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_lite_fast | 512 | 2.22 | 3.79 | 450.5 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | bt709 | 1024 | 10.90 | 11.07 | 91.7 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | cv2decolor | 1024 | 341.23 | 506.76 | 2.9 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | lu_rt_brief | 1024 | 12.58 | 12.88 | 79.5 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | lu_rt_brief_fast | 1024 | 4.78 | 5.20 | 209.1 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | gpep_copd | 1024 | 136.29 | 137.77 | 7.3 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours | 1024 | 93.25 | 95.71 | 10.7 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_fast | 1024 | 33.46 | 36.37 | 29.9 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_lite | 1024 | 22.78 | 23.50 | 43.9 |  |
| bench_pc-C-sizes_1t_20261228-0513.csv | pc-C-sizes | 1 | ours_lite_fast | 1024 | 5.15 | 6.60 | 194.1 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | bt709 | 160 | 0.07 | 0.08 | 13413.8 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | cv2decolor | 160 | 36.59 | 59.25 | 27.3 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt | 160 | 3.65 | 3.97 | 274.2 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt_brief | 160 | 3.14 | 3.37 | 318.3 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt_brief_fast | 160 | 1.12 | 1.56 | 895.4 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | gpep_copd | 160 | 2.07 | 2.20 | 483.0 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours | 160 | 5.82 | 6.32 | 171.9 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_fast | 160 | 1.97 | 2.84 | 508.1 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_lite | 160 | 4.51 | 5.02 | 222.0 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_lite_fast | 160 | 1.48 | 2.82 | 674.7 | THROTTLE? |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | bt709 | 224 | 0.48 | 0.51 | 2074.5 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | cv2decolor | 224 | 61.84 | 86.38 | 16.2 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt | 224 | 3.78 | 4.13 | 264.3 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt_brief | 224 | 3.25 | 3.46 | 307.7 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt_brief_fast | 224 | 1.15 | 1.72 | 870.9 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | gpep_copd | 224 | 4.52 | 4.64 | 221.5 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours | 224 | 8.20 | 8.71 | 122.0 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_fast | 224 | 2.67 | 3.53 | 374.7 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_lite | 224 | 5.20 | 5.71 | 192.3 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_lite_fast | 224 | 1.59 | 2.90 | 628.3 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | bt709 | 256 | 0.61 | 0.64 | 1632.9 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | cv2decolor | 256 | 67.21 | 129.54 | 14.9 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt | 256 | 3.83 | 4.17 | 261.4 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt_brief | 256 | 3.29 | 3.53 | 304.3 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | lu_rt_brief_fast | 256 | 1.22 | 1.63 | 819.1 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | gpep_copd | 256 | 5.78 | 5.95 | 173.1 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours | 256 | 9.30 | 9.76 | 107.5 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_fast | 256 | 3.12 | 4.01 | 320.2 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_lite | 256 | 5.45 | 5.94 | 183.6 |  |
| bench_pc-C_1t_20261228-0512.csv | pc-C | 1 | ours_lite_fast | 256 | 1.61 | 2.98 | 621.8 |  |
| bench_pc-GPU_20261228-0516.csv | pc-GPU | GPU | decolorful_net | 256 | 42.00 | 43.38 | 23.8 |  |
| bench_pc-GPU_20261228-0516.csv | pc-GPU | GPU | decolorful_net | 512 | 42.96 | 46.71 | 23.3 |  |
| bench_pc-GPU_20261228-0516.csv | pc-GPU | GPU | decolorful_net | 1024 | 58.74 | 60.63 | 17.0 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | bt709 | 256 | 0.62 | 0.68 | 1623.6 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | cv2decolor | 256 | 67.56 | 130.77 | 14.8 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | lu_rt | 256 | 3.81 | 4.13 | 262.8 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | lu_rt_brief | 256 | 3.31 | 3.56 | 301.9 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | ours | 256 | 9.31 | 9.82 | 107.4 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | ours_lite | 256 | 5.36 | 5.88 | 186.6 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | bt709 | 512 | 2.65 | 2.85 | 376.8 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | cv2decolor | 512 | 191.86 | 348.55 | 5.2 | THROTTLE? |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | lu_rt | 512 | 6.03 | 6.33 | 165.9 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | lu_rt_brief | 512 | 5.50 | 5.76 | 181.9 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | ours | 512 | 25.81 | 26.24 | 38.7 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | ours_lite | 512 | 8.49 | 9.03 | 117.8 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | bt709 | 1024 | 10.81 | 11.32 | 92.5 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | cv2decolor | 1024 | 343.14 | 508.30 | 2.9 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | lu_rt | 1024 | 12.82 | 13.19 | 78.0 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | lu_rt_brief | 1024 | 12.55 | 12.90 | 79.7 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | ours | 1024 | 93.71 | 96.18 | 10.7 |  |
| bench_pc-sizes_1t_20261217-0304.csv | pc-sizes | 1 | ours_lite | 1024 | 22.55 | 23.33 | 44.3 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | bt709 | 160 | 0.08 | 0.08 | 13262.6 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | bt709stretch | 160 | 0.09 | 0.12 | 10989.0 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | cv2decolor | 160 | 35.03 | 60.76 | 28.5 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | lu_rt | 160 | 3.79 | 4.25 | 263.7 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | lu_rt_brief | 160 | 3.44 | 3.71 | 290.3 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours | 160 | 6.40 | 7.20 | 156.2 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours_lite | 160 | 4.67 | 5.26 | 214.0 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours_f32 | 160 | 5.92 | 6.71 | 168.9 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | bt709 | 224 | 0.49 | 0.52 | 2054.0 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | bt709stretch | 224 | 0.52 | 0.56 | 1940.2 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | cv2decolor | 224 | 62.48 | 87.17 | 16.0 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | lu_rt | 224 | 3.81 | 4.27 | 262.3 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | lu_rt_brief | 224 | 3.51 | 3.79 | 285.2 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours | 224 | 8.64 | 9.36 | 115.8 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours_lite | 224 | 5.42 | 6.03 | 184.4 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours_f32 | 224 | 7.43 | 8.01 | 134.7 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | bt709 | 256 | 0.62 | 0.65 | 1612.1 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | bt709stretch | 256 | 0.66 | 0.71 | 1525.9 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | cv2decolor | 256 | 71.24 | 130.50 | 14.0 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | lu_rt | 256 | 3.81 | 4.34 | 262.7 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | lu_rt_brief | 256 | 3.51 | 3.81 | 284.5 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours | 256 | 9.78 | 10.42 | 102.3 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours_lite | 256 | 5.35 | 5.89 | 186.8 |  |
| bench_pc_0t_20261217-0302.csv | pc | 0 | ours_f32 | 256 | 8.56 | 9.35 | 116.9 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | bt709 | 160 | 0.08 | 0.08 | 13227.5 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | bt709stretch | 160 | 0.10 | 0.11 | 10111.2 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | cv2decolor | 160 | 34.76 | 60.11 | 28.8 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | lu_rt | 160 | 3.69 | 4.04 | 270.7 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | lu_rt_brief | 160 | 3.20 | 3.50 | 312.5 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours | 160 | 5.85 | 6.36 | 170.8 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours_lite | 160 | 4.50 | 5.00 | 222.0 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours_f32 | 160 | 5.55 | 6.14 | 180.0 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | bt709 | 224 | 0.49 | 0.68 | 2045.8 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | bt709stretch | 224 | 0.50 | 0.53 | 2001.8 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | cv2decolor | 224 | 63.73 | 88.89 | 15.7 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | lu_rt | 224 | 3.76 | 4.15 | 265.8 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | lu_rt_brief | 224 | 3.26 | 3.50 | 306.7 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours | 224 | 8.25 | 8.77 | 121.2 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours_lite | 224 | 5.23 | 5.81 | 191.3 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours_f32 | 224 | 7.21 | 7.85 | 138.6 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | bt709 | 256 | 0.61 | 0.64 | 1648.7 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | bt709stretch | 256 | 0.63 | 0.67 | 1576.8 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | cv2decolor | 256 | 67.71 | 131.19 | 14.8 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | lu_rt | 256 | 3.80 | 4.18 | 263.3 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | lu_rt_brief | 256 | 3.29 | 3.56 | 303.9 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours | 256 | 9.32 | 9.84 | 107.3 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours_lite | 256 | 5.41 | 5.94 | 185.0 |  |
| bench_pc_1t_20261217-0301.csv | pc | 1 | ours_f32 | 256 | 8.11 | 8.67 | 123.3 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | bt709 | 256 | 1.78 | 1.89 | 561.1 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | cv2decolor | 256 | 176.16 | 323.03 | 5.7 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt | 256 | 12.28 | 13.01 | 81.5 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt_brief | 256 | 10.02 | 10.38 | 99.8 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt_brief_fast | 256 | 3.19 | 4.55 | 313.2 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours | 256 | 29.03 | 29.65 | 34.4 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_fast | 256 | 10.36 | 12.77 | 96.6 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_lite | 256 | 16.34 | 17.36 | 61.2 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_lite_fast | 256 | 4.23 | 7.44 | 236.3 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | bt709 | 512 | 7.63 | 7.73 | 131.1 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | cv2decolor | 512 | 454.56 | 721.40 | 2.2 | THROTTLE? |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt | 512 | 15.74 | 16.36 | 63.6 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt_brief | 512 | 13.39 | 13.72 | 74.7 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt_brief_fast | 512 | 5.00 | 6.04 | 199.9 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours | 512 | 73.43 | 75.62 | 13.6 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_fast | 512 | 30.48 | 32.77 | 32.8 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_lite | 512 | 26.48 | 27.43 | 37.8 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_lite_fast | 512 | 6.01 | 9.22 | 166.3 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | bt709 | 1024 | 31.29 | 31.47 | 32.0 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | cv2decolor | 1024 | 914.89 | 1185.20 | 1.1 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt | 1024 | 34.24 | 35.10 | 29.2 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt_brief | 1024 | 32.28 | 32.70 | 31.0 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | lu_rt_brief_fast | 1024 | 11.15 | 12.24 | 89.7 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours | 1024 | 245.03 | 254.01 | 4.1 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_fast | 1024 | 108.70 | 114.78 | 9.2 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_lite | 1024 | 64.67 | 66.83 | 15.5 |  |
| bench_pi5-sizes_1t_20261229-0108.csv | pi5-sizes | 1 | ours_lite_fast | 1024 | 11.89 | 15.15 | 84.1 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | bt709 | 160 | 0.51 | 0.52 | 1954.4 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | cv2decolor | 160 | 77.17 | 124.85 | 13.0 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt | 160 | 11.52 | 12.58 | 86.8 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt_brief | 160 | 9.13 | 9.46 | 109.5 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt_brief_fast | 160 | 3.45 | 4.61 | 289.7 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours | 160 | 19.61 | 20.25 | 51.0 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_fast | 160 | 6.66 | 9.25 | 150.0 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_lite | 160 | 14.55 | 15.48 | 68.8 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_lite_fast | 160 | 4.54 | 7.49 | 220.3 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | bt709 | 224 | 1.00 | 1.04 | 1002.8 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | cv2decolor | 224 | 139.91 | 185.54 | 7.1 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt | 224 | 11.70 | 12.17 | 85.5 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt_brief | 224 | 9.41 | 9.72 | 106.2 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt_brief_fast | 224 | 3.52 | 5.19 | 283.9 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours | 224 | 25.20 | 25.87 | 39.7 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_fast | 224 | 9.39 | 11.84 | 106.5 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_lite | 224 | 16.63 | 17.59 | 60.1 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_lite_fast | 224 | 4.96 | 7.96 | 201.7 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | bt709 | 256 | 1.37 | 1.39 | 732.3 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | cv2decolor | 256 | 169.56 | 300.86 | 5.9 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt | 256 | 11.80 | 12.51 | 84.8 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt_brief | 256 | 9.57 | 9.90 | 104.5 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | lu_rt_brief_fast | 256 | 3.55 | 4.79 | 281.9 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours | 256 | 27.14 | 28.07 | 36.9 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_fast | 256 | 10.56 | 13.08 | 94.7 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_lite | 256 | 16.78 | 17.59 | 59.6 |  |
| bench_pi5_0t_20261229-0112.csv | pi5 | 0 | ours_lite_fast | 256 | 4.84 | 7.87 | 206.6 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | bt709 | 160 | 0.51 | 0.52 | 1957.3 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | cv2decolor | 160 | 74.33 | 118.56 | 13.5 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt | 160 | 11.76 | 13.00 | 85.0 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt_brief | 160 | 9.11 | 9.44 | 109.7 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt_brief_fast | 160 | 3.29 | 4.48 | 304.4 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours | 160 | 20.22 | 20.85 | 49.4 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_fast | 160 | 6.59 | 9.02 | 151.6 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_lite | 160 | 14.79 | 15.69 | 67.6 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_lite_fast | 160 | 4.39 | 7.59 | 227.6 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | bt709 | 224 | 1.00 | 1.05 | 1002.7 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | cv2decolor | 224 | 135.93 | 179.11 | 7.4 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt | 224 | 11.66 | 12.23 | 85.7 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt_brief | 224 | 9.35 | 9.68 | 106.9 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt_brief_fast | 224 | 3.46 | 4.98 | 288.9 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours | 224 | 26.05 | 26.63 | 38.4 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_fast | 224 | 9.33 | 11.75 | 107.2 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_lite | 224 | 17.15 | 18.03 | 58.3 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_lite_fast | 224 | 4.74 | 7.83 | 210.9 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | bt709 | 256 | 1.36 | 1.38 | 737.0 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | cv2decolor | 256 | 163.07 | 291.34 | 6.1 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt | 256 | 11.66 | 12.54 | 85.8 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt_brief | 256 | 9.54 | 9.86 | 104.8 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | lu_rt_brief_fast | 256 | 3.48 | 4.67 | 287.2 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours | 256 | 27.80 | 28.68 | 36.0 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_fast | 256 | 10.56 | 13.04 | 94.7 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_lite | 256 | 17.03 | 17.88 | 58.7 |  |
| bench_pi5_1t_20261229-0105.csv | pi5 | 1 | ours_lite_fast | 256 | 4.57 | 7.76 | 219.0 |  |

Source files: `timing/bench_laptop-sizes_1t_20261228-0525.csv`, `timing/bench_laptop-sizes_1t_20261228-0525.system.json`, `timing/bench_laptop_0t_20261228-0528.csv`, `timing/bench_laptop_0t_20261228-0528.system.json`, `timing/bench_laptop_1t_20261228-0523.csv`, `timing/bench_laptop_1t_20261228-0523.system.json`, `timing/bench_pc-C-dcn_1t_20261226-0120.csv`, `timing/bench_pc-C-dcn_1t_20261226-0120.system.json`, `timing/bench_pc-C-dcn_1t_20261228-0515.csv`, `timing/bench_pc-C-dcn_1t_20261228-0515.system.json`, `timing/bench_pc-C-sizes_1t_20261226-0118.csv`, `timing/bench_pc-C-sizes_1t_20261226-0118.system.json`, `timing/bench_pc-C-sizes_1t_20261228-0513.csv`, `timing/bench_pc-C-sizes_1t_20261228-0513.system.json`, `timing/bench_pc-C_1t_20261226-0117.csv`, `timing/bench_pc-C_1t_20261226-0117.system.json`, `timing/bench_pc-C_1t_20261228-0512.csv`, `timing/bench_pc-C_1t_20261228-0512.system.json`, `timing/bench_pc-GPU_20261228-0516.csv`, `timing/bench_pc-sizes_1t_20261217-0304.csv`, `timing/bench_pc-sizes_1t_20261217-0304.system.json`, `timing/bench_pc_0t_20261217-0302.csv`, `timing/bench_pc_0t_20261217-0302.system.json`, `timing/bench_pc_1t_20261217-0301.csv`, `timing/bench_pc_1t_20261217-0301.system.json`, `timing/bench_pi5-sizes_1t_20261229-0108.csv`, `timing/bench_pi5-sizes_1t_20261229-0108.system.json`, `timing/bench_pi5_0t_20261229-0112.csv`, `timing/bench_pi5_0t_20261229-0112.system.json`, `timing/bench_pi5_1t_20261229-0105.csv`, `timing/bench_pi5_1t_20261229-0105.system.json`

## Devices -- PC, laptop and Raspberry Pi 5: same outputs, latency, power, live runs

**Protocol.** The same code and frozen files on the three machines. Latency: bench_pipeline.py, one thread. Power: pi_power_bench.py, 60 s per method and size after a 15 s idle baseline, 20 s pause between methods, the Pi 5's own power-management readings summed over its rails (an estimate, not a wall meter). Live runs: live_demo.py; every frame's times are in the per-frame logs. Same outputs: device_check.py, the PC's choice and grey values against each device's own.


_device_tables.py: compiled from the CSVs of bench_pipeline.py, pi_power_bench.py, live_demo.py and device_check.py._

## Same output on every device

| Device | Comparisons | Fast path: different picks | Largest grey difference | Against the PC: different picks | Largest grey difference, same pick |
|---|---|---|---|---|---|
| PC | 64 | 0 | 3.3e-14 | (reference) | — |
| Laptop | 64 | 0 | 3.3e-14 | 0 | 2.2e-16 |
| Raspberry Pi 5 | 64 | 0 | 3.8e-14 | 0 | 1.4e-15 |

## Latency, one thread: median ms per frame (95th percentile)

| Size (px) | Method | PC | Laptop | Raspberry Pi 5 |
|---|---|---|---|---|
| 160 | bt709 | 0.07 (0.08) | 0.39 (0.48) | 0.51 (0.52) |
| 160 | bt709stretch | 0.10 (0.11) | — | — |
| 160 | ours | 5.82 (6.32) | 12.13 (12.85) | 20.22 (20.85) |
| 160 | ours_fast | 1.97 (2.84) | 3.77 (7.66) | 6.59 (9.02) |
| 160 | ours_lite | 4.51 (5.02) | 9.22 (10.00) | 14.79 (15.69) |
| 160 | ours_lite_fast | 1.48 (2.82) * | 2.73 (10.20) | 4.39 (7.59) |
| 160 | lu_rt | 3.65 (3.97) | 7.44 (7.96) | 11.76 (13.00) |
| 160 | lu_rt_brief | 3.14 (3.37) | 6.22 (6.52) | 9.11 (9.44) |
| 160 | lu_rt_brief_fast | 1.12 (1.56) | 2.08 (3.01) * | 3.29 (4.48) |
| 160 | cv2decolor | 36.59 (59.25) | 63.90 (111.65) | 74.33 (118.56) |
| 160 | gpep_copd | 2.07 (2.20) | — | — |
| 160 | ours_f32 | 5.55 (6.14) | — | — |
| 224 | bt709 | 0.48 (0.51) | 1.08 (1.17) | 1.00 (1.05) |
| 224 | bt709stretch | 0.50 (0.53) | — | — |
| 224 | ours | 8.20 (8.71) | 16.62 (17.23) | 26.05 (26.63) |
| 224 | ours_fast | 2.67 (3.53) | 5.10 (7.66) | 9.33 (11.75) |
| 224 | ours_lite | 5.20 (5.71) | 10.86 (11.60) | 17.15 (18.03) |
| 224 | ours_lite_fast | 1.59 (2.90) | 3.00 (11.13) | 4.74 (7.83) |
| 224 | lu_rt | 3.78 (4.13) | 7.64 (8.63) | 11.66 (12.23) |
| 224 | lu_rt_brief | 3.25 (3.46) | 6.42 (6.76) | 9.35 (9.68) |
| 224 | lu_rt_brief_fast | 1.15 (1.72) | 2.18 (3.16) | 3.46 (4.98) |
| 224 | cv2decolor | 61.84 (86.38) | 114.57 (163.44) | 135.93 (179.11) |
| 224 | gpep_copd | 4.52 (4.64) | — | — |
| 224 | ours_f32 | 7.21 (7.85) | — | — |
| 256 | bt709 | 0.61 (0.64) | 1.64 (1.74) | 1.36 (1.38) |
| 256 | bt709stretch | 0.63 (0.67) | — | — |
| 256 | ours | 9.30 (9.76) | 19.46 (20.12) | 27.80 (28.68) |
| 256 | ours_fast | 3.12 (4.01) | 5.94 (7.71) | 10.56 (13.04) |
| 256 | ours_lite | 5.45 (5.94) | 11.52 (12.25) | 17.03 (17.88) |
| 256 | ours_lite_fast | 1.61 (2.98) | 3.00 (11.46) * | 4.57 (7.76) |
| 256 | lu_rt | 3.83 (4.17) | 7.72 (8.31) | 11.66 (12.54) |
| 256 | lu_rt_brief | 3.29 (3.53) | 6.58 (6.96) | 9.54 (9.86) |
| 256 | lu_rt_brief_fast | 1.22 (1.63) | 2.26 (2.98) | 3.48 (4.67) |
| 256 | cv2decolor | 67.21 (129.54) | 118.59 (233.80) | 163.07 (291.34) |
| 256 | gpep_copd | 5.78 (5.95) | — | — |
| 256 | dcn_a | 2074.05 (2376.05) | — | — |
| 256 | ours_f32 | 8.11 (8.67) | — | — |
| 512 | bt709 | 2.64 (2.72) | 6.44 (6.53) | 7.63 (7.73) |
| 512 | ours | 25.88 (26.36) | 54.66 (65.91) | 73.43 (75.62) |
| 512 | ours_fast | 9.13 (9.97) | 18.54 (21.21) | 30.48 (32.77) |
| 512 | ours_lite | 8.59 (9.22) | 20.23 (21.52) | 26.48 (27.43) |
| 512 | ours_lite_fast | 2.22 (3.79) | 4.03 (12.92) | 6.01 (9.22) |
| 512 | lu_rt | 6.03 (6.33) | 12.78 (13.25) | 15.74 (16.36) |
| 512 | lu_rt_brief | 5.54 (5.85) | 11.60 (11.88) | 13.39 (13.72) |
| 512 | lu_rt_brief_fast | 2.00 (2.41) | 3.65 (4.48) | 5.00 (6.04) |
| 512 | cv2decolor | 191.87 (349.03) * | 349.22 (641.44) * | 454.56 (721.40) * |
| 512 | gpep_copd | 34.09 (34.67) | — | — |
| 512 | dcn_a | 2080.71 (2096.18) | — | — |
| 1024 | bt709 | 10.90 (11.07) | 28.44 (28.62) | 31.29 (31.47) |
| 1024 | ours | 93.25 (95.71) | 188.06 (211.23) | 245.03 (254.01) |
| 1024 | ours_fast | 33.46 (36.37) | 64.52 (149.18) * | 108.70 (114.78) |
| 1024 | ours_lite | 22.78 (23.50) | 51.51 (52.21) | 64.67 (66.83) |
| 1024 | ours_lite_fast | 5.15 (6.60) | 8.70 (16.87) | 11.89 (15.15) |
| 1024 | lu_rt | 12.82 (13.19) | 28.63 (29.41) | 34.24 (35.10) |
| 1024 | lu_rt_brief | 12.58 (12.88) | 27.20 (27.53) | 32.28 (32.70) |
| 1024 | lu_rt_brief_fast | 4.78 (5.20) | 8.16 (8.97) | 11.15 (12.24) |
| 1024 | cv2decolor | 341.23 (506.76) | 610.50 (913.23) | 914.89 (1185.20) |
| 1024 | gpep_copd | 136.29 (137.77) | — | — |
| 1024 | dcn_a | 2130.19 (2135.90) | — | — |

\* the run slowed by more than 10 % from start to end.

## Power on the device (sustained)

| Device | Size (px) | Method | Median ms | Board power (W) | Idle (W) | Energy per frame (mJ) | Above idle (mJ) | Peak temperature (°C) | Clock (MHz) | Memory (MB) | Throttled |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Raspberry Pi 5 | 160 | bt709 | 0.51 | — | — | — | — | 57.6 | 2400 | 66 | 0x0 |
| Raspberry Pi 5 | 160 | ours_fast | 6.72 | — | — | — | — | 59.8 | 2400 | 83 | 0x0 |
| Raspberry Pi 5 | 160 | ours_lite_fast | 4.59 | — | — | — | — | 59.8 | 2400 | 86 | 0x0 |
| Raspberry Pi 5 | 160 | lu_rt_brief_fast | 3.28 | — | — | — | — | 60.4 | 2400 | 82 | 0x0 |
| Raspberry Pi 5 | 160 | cv2decolor | 77.97 | — | — | — | — | 60.9 | 2400 | 93 | 0x0 |
| Raspberry Pi 5 | 224 | bt709 | 1.00 | — | — | — | — | 62.6 | 2400 | 84 | 0x0 |
| Raspberry Pi 5 | 224 | ours_fast | 9.18 | — | — | — | — | 61.5 | 2400 | 87 | 0x0 |
| Raspberry Pi 5 | 224 | ours_lite_fast | 4.69 | — | — | — | — | 60.4 | 2400 | 90 | 0x0 |
| Raspberry Pi 5 | 224 | lu_rt_brief_fast | 3.47 | — | — | — | — | 60.4 | 2400 | 84 | 0x0 |
| Raspberry Pi 5 | 224 | cv2decolor | 115.06 | — | — | — | — | 60.9 | 2400 | 105 | 0x0 |
| Raspberry Pi 5 | 256 | bt709 | 1.37 | — | — | — | — | 62.6 | 2400 | 86 | 0x0 |
| Raspberry Pi 5 | 256 | ours_fast | 10.46 | — | — | — | — | 61.5 | 2400 | 88 | 0x0 |
| Raspberry Pi 5 | 256 | ours_lite_fast | 4.74 | — | — | — | — | 60.4 | 2400 | 93 | 0x0 |
| Raspberry Pi 5 | 256 | lu_rt_brief_fast | 3.65 | — | — | — | — | 60.4 | 2400 | 87 | 0x0 |
| Raspberry Pi 5 | 256 | cv2decolor | 201.42 | — | — | — | — | 60.9 | 2400 | 114 | 0x0 |
| Raspberry Pi 5 | 512 | bt709 | 7.66 | — | — | — | — | 62.6 | 2400 | 101 | 0x0 |
| Raspberry Pi 5 | 512 | ours_fast | 31.21 | — | — | — | — | 61.5 | 2400 | 98 | 0x0 |
| Raspberry Pi 5 | 512 | ours_lite_fast | 6.31 | — | — | — | — | 60.4 | 2400 | 117 | 0x0 |
| Raspberry Pi 5 | 512 | lu_rt_brief_fast | 5.13 | — | — | — | — | 60.9 | 2400 | 92 | 0x0 |
| Raspberry Pi 5 | 512 | cv2decolor | 434.77 | — | — | — | — | 60.9 | 2400 | 170 | 0x0 |

## Live and clip runs

| Run | Device | Source | Frames | Seconds | Source frames/s | Processed frames/s | Dropped | Width (px) | BT.709 ms | Ours ms | Rival ms | Max temperature (°C) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pc_20261228-034459_cam | PC | cam | 1282 | 64.6 | 20.1 | 19.8 | 16 | 256 | 0.35 | 2.33 | — | — |
| pc_20261228-034720_cam | PC | cam | 2035 | 159.6 | 20.0 | 12.7 | 1152 | 256 | 0.31 | 2.69 | 51.17 | — |
| pc_20261228-035040_cam | PC | cam | 1384 | 53.7 | 27.8 | 25.8 | 106 | 256 | 0.29 | 7.26 | — | — |
| pc_20261228-035259_clip | PC | clip | 924 | 52.5 | 17.6 | 17.6 | 0 | 256 | 0.29 | 2.40 | 48.01 | — |
| pc_20261228-035449_clip-rt | PC | clip-rt | 924 | 30.8 | 29.9 | 29.9 | 0 | 256 | 0.34 | 2.50 | — | — |
| pc_20261228-041819_cam | PC | cam | 479 | 36.7 | 21.4 | 13.0 | 306 | 256 | 0.33 | 2.41 | 50.06 | — |
| pc_20261228-045047_cam | PC | cam | 2027 | 124.6 | 21.9 | 16.3 | 705 | 256 | 0.36 | 2.59 | — | — |
| pc_20261228-045332_cam | PC | cam | 2014 | 210.4 | 22.2 | 9.6 | 2665 | 256 | 0.33 | 2.41 | 43.80 | — |
| laptop_20261228-053447_clip | Laptop | clip | 924 | 91.4 | 10.1 | 10.1 | 0 | 256 | 0.53 | 4.17 | 83.44 | — |
| laptop_20261228-053620_clip-rt | Laptop | clip-rt | 924 | 30.8 | 29.9 | 29.9 | 0 | 256 | 0.78 | 4.47 | — | — |
| laptop_20261228-053652_clip | Laptop | clip | 2637 | 255.5 | 10.3 | 10.3 | 0 | 256 | 0.57 | 5.63 | 75.59 | — |
| laptop_20261228-054108_clip-rt | Laptop | clip-rt | 2636 | 105.6 | 25.0 | 24.9 | 1 | 256 | 0.82 | 10.08 | — | — |
| laptop_20261228-054935_cam | Laptop | cam | 1687 | 181.0 | 26.8 | 9.3 | 3166 | 256 | 1.31 | 5.31 | — | — |
| laptop_20261228-055310_cam | Laptop | cam | 1034 | 284.5 | 23.3 | 3.6 | 5595 | 256 | 1.21 | 5.34 | 116.95 | — |
| pi5_20261229-014541_clip | Raspberry Pi 5 | clip | 924 | 128.3 | 7.2 | 7.2 | 0 | 256 | 1.03 | 7.27 | 115.79 | 60.0 |
| pi5_20261229-014750_clip-rt | Raspberry Pi 5 | clip-rt | 924 | 30.8 | 29.9 | 29.9 | 0 | 256 | 1.17 | 8.10 | — | 59.0 |
| pi5_20261229-014822_clip | Raspberry Pi 5 | clip | 2637 | 343.0 | 7.7 | 7.7 | 0 | 256 | 1.01 | 9.23 | 107.80 | 60.6 |
| pi5_20261229-015405_clip-rt | Raspberry Pi 5 | clip-rt | 2637 | 105.6 | 25.0 | 25.0 | 0 | 256 | 1.02 | 9.29 | — | 56.8 |
| pi5_20261229-020124_cam | Raspberry Pi 5 | cam | 7646 | 492.4 | 29.9 | 15.5 | 7092 | 256 | 1.93 | 11.25 | — | 65.0 |
| pi5_20261229-021013_cam | Raspberry Pi 5 | cam | 2267 | 761.9 | 23.7 | 3.0 | 15771 | 256 | 1.53 | 12.23 | 187.41 | 61.7 |
| pi5_20261229-022422_cam | Raspberry Pi 5 | cam | 8353 | 505.0 | 23.5 | 16.5 | 3512 | 256 | 1.86 | 10.61 | — | 65.5 |
| pi5_20261229-024138_cam | Raspberry Pi 5 | cam | 253 | 91.7 | 26.8 | 2.7 | 2202 | 256 | 1.93 | 10.09 | 167.58 | 59.0 |

Source: clip = every frame of the clip once; clip-rt = the clip played in real time; cam = USB webcam; picam = Pi camera. In 'clip' runs the source waits for the program, so its rate is the processing rate.

Source files: `DEVICES/check_laptop.csv`, `DEVICES/check_pc.csv`, `DEVICES/check_pi5.csv`, `DEVICES/latency.csv`, `DEVICES/live.csv`, `DEVICES/power.csv`

