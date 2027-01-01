# The Python files and how to run them

Run every command from the repository folder (the folder with `README.md`), for example `python src/evaluate_test.py`. Most scripts explain their options with `--help`, and
each file starts with a description. Results go to `results/<study>/`. Times are for a Ryzen 5 7600X with an RTX 4060.

Files marked "module" have no command of their own: other files import them.

**Contents:** [Method](#1-the-method) · [Shared parts](#2-shared-parts) · [Image sets and splits](#3-image-sets-and-splits) · [Design](#4-design-learning-the-list-and-ablation-studies) ·
[Test sets](#5-evaluation-on-the-test-sets) · [Recognition](#6-recognition-test) · [Speed and live demo](#7-speed-and-live-demo) · [Tables and figures](#8-tables-and-figures) · [Self-test](#9-self-test)

## 1. The method

Needs NumPy and OpenCV only.

| File | What it does | How to use it |
|---|---|---|
| `pipeline.py` | **The method.** Cues, choice of the weighting, weighted sum. Every other script uses it | `from pipeline import Decolorizer` (example in the [main README](../README.md#quick-start)) |
| `fastpath.py` | The same output with less arithmetic: skips weightings that cannot win | module; `Decolorizer.load("models/final_np.npz", fast=True)` |
| `lu_rt.py` | The energy and the real-time method of Lu et al. (2012), reimplemented | module; `get_any("lu_rt_brief")(image)` from `decolorizers.py` |
| `cues.py`, `color.py` | The cues; conversion from sRGB to CIELAB | modules |
| `pi_decolor.py` | The method in the smallest form, with a check and a quick timing | `python src/pi_decolor.py --self-test --weights models/final_np.npz`<br>`python src/pi_decolor.py --bench --size 256 --weights models/final_np.npz` |

## 2. Shared parts

| File | What it does | How to use it |
|---|---|---|
| `decolorizers.py` | Every conversion behind one name: `bt709`, `bt709stretch`, `cv2decolor`, `lu_rt`, `lu_rt_brief`, `ours:models/final_np.npz` | `from decolorizers import get_any; gray = get_any("cv2decolor")(image)` |
| `metrics.py` | The contrast measures CCPR, CCFR, E and CCPR-iso; Wilcoxon test, bootstrap interval | `from metrics import contrast_metrics; contrast_metrics(rgb, gray)["E"]` with both images from 0 to 1 |
| `fast_metrics.py` | The same numbers, faster when many conversions of one image are scored | `ContrastScorer(rgb).E(gray)` |
| `stats_tools.py` | The tests of every table: Wilcoxon, Holm, effect size, Friedman, Nemenyi | module |
| `m2common.py`, `m2setup.py` | Development images, held-out parts, cues of the studies, parallel work | modules |
| `paths.py` | Where every file goes | module |
| `device.py` | Recognizes the computer and sets threads and priority | `python src/device.py` prints what it found |
| `threads.py`, `timing.py` | Fixed number of threads; one way to measure time | modules |

## 3. Image sets and splits

| File | What it does | How to run it |
|---|---|---|
| `prep_datasets.py` | Copies the colour originals out of the Color250 and Čadík downloads | `python src/prep_datasets.py --cadik data/Cadik --color250 data/Color250/images` |
| `prep_flowers.py` | Downloads Flowers-102 and sorts it by class | `python src/prep_flowers.py --out data/Flowers102` |
| `build_splits.py` | Makes `splits/`: development images, excluded test images, recognition splits. The result is in the repository | command in the file |
| `prep_clip.py` | Makes a small copy of a video for the tests on video | `python src/prep_clip.py my_video.mp4 data/clips/demo_clip_640.mp4` |
| `make_scene_clip.py` | Makes a video with known scene changes from DIV2K images | `python src/make_scene_clip.py`<br>own video: `python src/make_scene_clip.py --recorded my_video.mp4 --changes auto` |

## 4. Design: learning the list, and ablation studies

Development images only. The studies build on each other, so run them in the order of `scripts/run_all.ps1 -Phase A`. Finished runs are kept in `results/_runs/` and read back; `--force` computes them again.

| File | What it does | How to run it | Writes | Time |
|---|---|---|---|---|
| `cue_search.py` | Best weighting of every development image, weights not negative. The result is in `artifacts/targets/` | command in the file | `artifacts/targets/t_rgbchroma_dev.csv` | |
| `targets_v2.py` | The same for any set of cues and for weights of any sign | `python src/targets_v2.py --cues R,G,B,CHROMA --constraint affine` | `artifacts/targets/` | |
| `codebook_v2.py` | Condenses the best weightings into a list (k-means and five other ways) | `python src/codebook_v2.py --k 16 --method kmeans --seed 0` | `artifacts/codebooks/` | |
| `selectors_v2.py`, `fusion_vit.py` | The learned selectors of the studies (Vision Transformer, CNN and others). The released method has none | modules | | |
| `ablate.py` | **One ablation study per call.** Names: `REF`, `D1`–`D18`, `D21q`, `D23`, `A2`, `A3` | `python src/ablate.py --list`<br>`python src/ablate.py --study D8` | `results/D8/` | 1–48 min each |
| `oracle_study.py` | How good the search for the best weighting is | `python src/oracle_study.py` | `results/D6/` | 44 min |
| `theory_stats.py` | The shape of the contrast score over the weights | `python src/theory_stats.py` | `results/S1/`, `S2/` | 9 min |
| `d20_cue_resolution.py` | At which resolution the chroma cue can be estimated | `python src/d20_cue_resolution.py`<br>`… --final` | `results/D20/`, `D20F/` | 8 min each |
| `generalize.py` | List learned without one image source (G1); gap to the best weighting (G2) | `python src/generalize.py --test both`<br>`… --test G1 --final`<br>`… --test G2 --frozen` | `results/G1/`, `G1F/`, `G2/` | 16–63 min |
| `r6_review.py` | Every variant against the best one of its table | `python src/r6_review.py` | `results/R6/` | seconds |
| `freeze.py` | Learns the final list from all development images and writes `models/` | `python src/freeze.py --study A3 --arm "K = 96" --lite` | `models/` | |

## 5. Evaluation on the test sets

| File | What it does | How to run it | Writes | Time |
|---|---|---|---|---|
| `evaluate_test.py` | **The main comparison**: every method on Color250, Čadík and Kodak. `--nr` adds NIQE and BRISQUE | `python src/evaluate_test.py --nr` | `results/TEST/` | 11 min |
| `external_methods.py` | Runs the authors' code of GPEP/COPD and DeColorful-Net ([download](../data/README.md#code-of-other-authors-not-included)) | `python src/external_methods.py --check`<br>`… --export` | `external_outputs/` | 1 min |
| `test_diagnostics.py` | Clipped pixels; the method with a limit on clipping; photos that occur in two sets | `python src/test_diagnostics.py --nr` | `results/TESTDIAG/` | 2 min |
| `near_pairs.py` | The score with fidelity measured between neighbouring pixels | `python src/near_pairs.py` | `results/NEAR/` | 5 min |
| `paper_checks.py` | Small checks quoted in the text: five lists, wins and losses, skipped weightings | `python src/paper_checks.py` | `results/CHECKS/` | 1 min |
| `e4_human.py` | Agreement of the measures with the observers of Čadík's study | `python src/e4_human.py --nr` | `results/E4/` | seconds |

## 6. Recognition test

Needs the graphics card in practice.

| File | What it does | How to run it | Writes | Time |
|---|---|---|---|---|
| `downstream.py` | Trains MobileNetV3-Large and ResNet-18 on grey images of each conversion (UC Merced, AID, Flowers-102; five seeds) | `python src/downstream.py`<br>`… --datasets Flowers102 --classifiers mnv3l --seeds 0` | `results/DOWNSTREAM/` | 6 h |
| `downstream_posthoc.py` | Why Flowers-102 loses accuracy: one weighting for all images, no chroma cue, few training images | `python src/downstream_posthoc.py`<br>`… --datasets UCM AID --few 10` | `results/DOWNSTREAM_POSTHOC/` | 28 min – 2.4 h |

## 7. Speed and live demo

| File | What it does | How to run it | Writes |
|---|---|---|---|
| `live_demo.py` | **Live demo** with a webcam, a Pi camera or a video file. Records a video and the time of every frame | `python src/live_demo.py --cam usb:0 --record`<br>`… --rival cv2decolor` (beside ours)<br>`… --cam file:my_video.mp4 --headless --record` | `results/live/` |
| `cam_probe.py` | How many frames the webcam itself delivers | `python src/cam_probe.py --cam usb:0` | `results/live/` |
| `trim_demo.py` | Cuts a recorded video together with its log; finds flashing parts | `python src/trim_demo.py --video VIDEO.mp4 --sheet`<br>`… --keep 12-45,1:10-1:35` | beside the video |
| `bench_pipeline.py` | Time per frame of every method | `python src/bench_pipeline.py --threads 1 --images data/Color250_rgb --model models/final_np.npz --model-lite models/lite_np.npz --methods bt709,cv2decolor,ours_fast,ours_lite_fast` | `results/timing/` |
| `pi_power_bench.py` | One minute of continuous load per method: time, temperature, memory (also runs on a PC) | `python src/pi_power_bench.py --images data/Color250_rgb --sizes 256 --duration 60 --methods ours_fast,cv2decolor` | `results/power/` |
| `equivalence.py` | Checks that the fast code gives the same output as the plain code | `python src/equivalence.py`<br>`… --lu` | `results/EQUIV/`, `EQUIV_LU/` |
| `device_check.py` | Checks that this computer gives the same output as the PC | `python src/device_check.py` | `results/DEVICES/` |
| `device_tables.py` | Collects the measurements of all devices in one table | `python src/device_tables.py` | `results/DEVICES/` |
| `video_runtime.py` | Rules against switching between weightings in a video (D19, D19S); cost of each part (S7) | `python src/video_runtime.py --study D19S`<br>`… --study S7` | `results/D19/`, `D19S/`, `S7/` |

## 8. Tables and figures

| File | What it does | How to run it | Writes |
|---|---|---|---|
| `paper_tables.py` | Collects the table of every study in one file | `python src/paper_tables.py` | `results/ALL_TABLES.md` |
| `paper_figures.py` | Draws Figs. 1–9, S1, S2, S4, S13 and S14 | `python src/paper_figures.py`<br>`… --only 7 S1` | `figures/redrawn/` |
| `qualitative.py` | Example pictures chosen by fixed rules (Figs. S3, S5–S12) and one sheet per test image with all methods | `python src/qualitative.py`<br>`… --only section6 failures` | `results/QUAL/` |
| `check_paper_tables.py` | Compares every number in the tables of the article (Word files) with the result files | `python src/check_paper_tables.py --main article.docx --supp supplement.docx` | prints the result |

Which figure comes from which command: [figures/README.md](../figures/README.md). Which table comes from which folder: [results/README.md](../results/README.md).

## 9. Self-test

| File | What it does | How to run it | Time |
|---|---|---|---|
| `test_m2.py` | 76 checks of the whole code on made-up images in a temporary folder. Needs all packages of `requirements.txt` | `python src/test_m2.py` | 3 min |
