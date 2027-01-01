# Results

The result files behind every table and figure. [`ALL_TABLES.md`](ALL_TABLES.md) shows all tables of the scripts in one page; each folder also has its `table.md`.

| File in a folder | Content |
|---|---|
| `table.csv`, `table.md` | the finished table |
| `per_image*.csv` | one row per image, method and seed |
| `seed_means.csv` | one row per seed |
| `pairwise_*.csv` | tests of each method against the proposed one |
| `meta.json` | settings |

The values of every single run (`_runs/`, `DOWNSTREAM/runs/`, `DOWNSTREAM_POSTHOC/runs/`) are in `results-complete-3.0.0.zip` in [Zenodo](https://doi.org/10.5281/zenodo.22758732). Unpack it over the repository folder.

## Tables of the article

| Table | Shows | Folder or file | Script in `src/` |
|---|---|---|---|
| 1 | sizes of the sets | `splits/` |  |
| 2 | Contrast on the three test sets | `TEST/table_*.csv` | `evaluate_test.py` |
| 3 | Lead of the method, with tests | `TEST/pairwise_*.csv` | `evaluate_test.py` |
| 4 | Other versions of E | `TEST/, NEAR/` | `evaluate_test.py, near_pairs.py` |
| 5 | NIQE, BRISQUE, clipped pixels | `TEST/, TESTDIAG/` | `evaluate_test.py, test_diagnostics.py` |
| 6 | Agreement with observers | `E4/, NEAR/` | `e4_human.py, near_pairs.py` |
| 7 | Length of the list, limits on clipping | `A3/` | `ablate.py --study A3` |
| 8 | Cues, sign of the weights, rule | `A2/` | `ablate.py --study A2` |
| 9 | Learned selectors and the energy | `D14/, D23/` | `ablate.py --study D14, D23` |
| 10 | Seventeen design questions | `D1/–D5/, D7/–D18/` | `ablate.py` |
| 11 | Share of the possible gain | `G2/, G1F/, G1/` | `generalize.py` |
| 12 | Time per frame | `DEVICES/latency.csv` | `bench_pipeline.py, device_tables.py` |
| 13 | Continuous load on the Raspberry Pi 5 | `DEVICES/power.csv` | `pi_power_bench.py` |
| 14 | Running videos | `DEVICES/live.csv` | `live_demo.py` |
| 15 | Rules against switching | `D19S/` | `video_runtime.py --study D19S` |
| 16 | Recognition | `DOWNSTREAM/` | `downstream.py` |
| 17 | Flowers-102, other ways to choose | `DOWNSTREAM_POSTHOC/` | `downstream_posthoc.py` |

## Tables of the supplement

| Table | Shows | Folder | Script in `src/` |
|---|---|---|---|
| S2 | Cues. C: chroma cue; MSR: Multiscale Retinex | [`D1/`](D1) | `ablate.py --study D1` |
| S3 | Definition of the chroma cue | [`D2/`](D2) | `ablate.py --study D2` |
| S4 | Colour space of the chroma cue | [`D3/`](D3) | `ablate.py --study D3` |
| S5 | Normalization of the chroma cue | [`D4/`](D4) | `ablate.py --study D4` |
| S6 | Constraint on the weights | [`D5/`](D5) | `ablate.py --study D5` |
| S7 | Search for the best weighting, compared with a dense grid (1,670 development images, weights not negative) | [`D6/`](D6) | `oracle_study.py` |
| S8 | Score used to rank the weightings during training | [`D7/`](D7) | `ablate.py --study D7` |
| S9 | Size of the list with the learned selector | [`D8/`](D8) | `ablate.py --study D8` |
| S10 | Construction of the list | [`D9/`](D9) | `ablate.py --study D9` |
| S11 | BT.709 on the list | [`D10/`](D10) | `ablate.py --study D10` |
| S12 | Training target of the selector (T: temperature) | [`D11/`](D11) | `ablate.py --study D11` |
| S13 | Loss of the selector | [`D12/`](D12) | `ablate.py --study D12` |
| S14 | Selection and regression | [`D13/`](D13) | `ablate.py --study D13` |
| S15 | Type of the selector | [`D14/`](D14) | `ablate.py --study D14` |
| S16 | Shape of the Vision Transformer | [`D15/`](D15) | `ablate.py --study D15` |
| S17 | Size of the thumbnail | [`D16/`](D16) | `ablate.py --study D16` |
| S18 | Training of the Vision Transformer | [`D17/`](D17) | `ablate.py --study D17` |
| S19 | Use of the output of the selector | [`D18/`](D18) | `ablate.py --study D18` |
| S20 | Precision of the arithmetic | [`D21q/`](D21q) | `ablate.py --study D21q` |
| S21 | Resolution at which the chroma cue is estimated (reference model) | [`D20/`](D20) | `d20_cue_resolution.py` |
| S22 | Cues, constraint and selection rule combined | [`A2/`](A2) | `ablate.py --study A2` |
| S23 | Size of the list and limits on clipping (weights of any sign, energy) | [`A3/`](A3) | `ablate.py --study A3` |
| S24 | List and selection rule crossed (weights not negative) | [`D23/`](D23) | `ablate.py --study D23` |
| S25 | Resolution at which the chroma cue is estimated, with the choice repeated (64 affine weightings, energy) | [`D20F/`](D20F) | `d20_cue_resolution.py --final` |
| S26 | Rule for the choice of a variant, applied to every study | [`R6/`](R6) | `r6_review.py` |
| S27 | Seven designs with both versions of the E-score (development images) | [`NEAR/`](NEAR) | `near_pairs.py` |
| S28 | Pairs of designs with both versions of the E-score (development images) | [`NEAR/`](NEAR) | `near_pairs.py` |
| S29 | Methods, sources of their images, and number of images per set | [`TEST/`](TEST) | `evaluate_test.py` |
| S30 | Color250: difference from the proposed method and Holm-corrected p value | [`TEST/`](TEST) | `evaluate_test.py` |
| S31 | Čadík: difference from the proposed method and Holm-corrected p value | [`TEST/`](TEST) | `evaluate_test.py` |
| S32 | Kodak-24: difference from the proposed method and Holm-corrected p value | [`TEST/`](TEST) | `evaluate_test.py` |
| S33 | E of the proposed method with five lists | [`CHECKS/`](CHECKS) | `paper_checks.py` |
| S34 | Number of images on which the frozen method has the higher E | [`CHECKS/`](CHECKS) | `paper_checks.py` |
| S35 | Mean absolute difference between the printed values of Lu et al. and ours (threshold 5, seven conversions per image) | [`NEAR/`](NEAR) | `near_pairs.py` |
| S36 | E with CCFR from neighbouring pixels: all methods on the test sets (post hoc) | [`NEAR/`](NEAR) | `near_pairs.py` |
| S37 | Definitions of equal lightness in CCPR-iso | [`TEST/`](TEST) | `evaluate_test.py` |
| S38 | Share of pairs of almost equal lightness (ΔL∗ ≤ 2) that BT.709 maps closer together than a given number of grey levels (scale 0–100) | [`TEST/`](TEST) | `evaluate_test.py` |
| S39 | Pixels limited to 0 or 1 by the frozen method | [`TESTDIAG/`](TESTDIAG) | `test_diagnostics.py` |
| S40 | The frozen method with a limit: only weightings that clip at most 10% of the sampled pixels are allowed (post hoc) | [`TESTDIAG/`](TESTDIAG) | `test_diagnostics.py` |
| S41 | Correlation of the loss in BRISQUE (proposed minus BT.709) with two possible causes (post hoc) | [`QUAL/`](QUAL) | `qualitative.py` |
| S42 | Agreement of the measures with the observers of Čadík's study (24 images, seven conversions) | [`E4/`](E4), [`NEAR/`](NEAR) | `e4_human.py`, `near_pairs.py` |
| S43 | Agreement of E at a single threshold with the observers (Kendall's τ) | [`CHECKS/`](CHECKS), [`NEAR/`](NEAR) | `paper_checks.py`, `near_pairs.py` |
| S44 | List built without one development source and tested on it: reference model (planned test) | [`G1/`](G1) | `generalize.py --test G1` |
| S45 | List built without one development source and tested on it: frozen design (post hoc) | [`G1F/`](G1F) | `generalize.py --test G1 --final` |
| S46 | Gap between the proposed method and the best weighting, per set (256×256 pixels) | [`G2/`](G2) | `generalize.py --test G2 --frozen` |
| S47 | Separate maxima of E over the weights (1,670 development images) | [`S1/`](S1) | `theory_stats.py` |
| S48 | Check of the faster code against the original code | [`EQUIV/`](EQUIV) | `equivalence.py` |
| S49 | The same check for Lu RT (brief) in the faster code | [`EQUIV_LU/`](EQUIV_LU) | `equivalence.py --lu` |
| S50 | The same output on every device | [`DEVICES/`](DEVICES) | `device_tables.py` |
| S51 | Time per frame in milliseconds with one thread: median (95th percentile) | [`DEVICES/`](DEVICES) | `device_tables.py` |
| S52 | Time per frame at 256×256 pixels with the default number of threads of the libraries, in milliseconds: median (95th percentile) | [`timing/`](timing) | `bench_pipeline.py` |
| S53 | Parts of the plain code at 256×256 pixels on the PC | [`S7/`](S7) | `video_runtime.py --study S7` |
| S54 | Sustained load on the Raspberry Pi 5, one thread, 60s for each run | [`DEVICES/`](DEVICES) | `device_tables.py` |
| S55 | Runs with recorded videos, and the camera runs that are used in the article or in this file | [`DEVICES/`](DEVICES) | `device_tables.py` |
| S56 | Temporal smoothing on three videos | [`D19S/`](D19S) | `video_runtime.py --study D19S` |
| S57 | Recognition: the proposed method against each other conversion | [`DOWNSTREAM/`](DOWNSTREAM) | `downstream.py` |
| S58 | Recognition with other choices of the weighting (post hoc) | [`DOWNSTREAM_POSTHOC/`](DOWNSTREAM_POSTHOC) | `downstream_posthoc.py` |

Table S1 lists the order of the experiments and has no result file.

## Other folders

| Folder | Content |
|---|---|
| `REF/` | the reference model of the ablation studies |
| `D19/` | smoothing on a clip without scene changes |
| `D22/` | empty: this study was planned for a network, and the frozen method has none |
| `S2/` | how far the best weighting of an image is from the list |
| `power/`, `timing/`, `live/` | raw measurements of the PC, the laptop and the Raspberry Pi 5. `live/` holds the time of every frame of each run |

In file names, `1t` means one thread, `0t` the default number of threads, `clip` every frame of a video once, `clip-rt` a video in real time, `cam` a webcam.
