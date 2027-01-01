# Figures

Reduced copies (at most 2,000 pixels wide). The full-resolution files are in `figures-3.0.0.zip` in [Zenodo](https://doi.org/10.5281/zenodo.22758732).
No picture was made by a generative model. Images inside the figures belong to the authors of the image sets.

| Figure | Shows | Made by |
|---|---|---|
| `Fig1_teaser` | The blind spot of a fixed formula | `python src/paper_figures.py --only 1` |
| `Fig2_examples` | Seven Color250 images and their conversions | `… --only 2` |
| `Fig3_overview` | Overview of the method | `… --only 3` |
| `Fig4_speed_quality` | Quality and speed | `… --only 4` |
| `Fig5_convex_affine` | Weights that are not negative against weights of any sign | `… --only 5` |
| `Fig6_landscapes` | The contrast score over the weights of two images | `… --only 6` |
| `Fig7_latency` | Time per frame against image size on three devices | `… --only 7` |
| `Fig8_live_demo` | Live demonstration | `… --only 8` |
| `Fig9_failures` | The three Color250 images with the largest loss against BT.709 | `… --only 9` |
| `FigS1_average_ranks` | Average ranks of E with the Nemenyi critical difference | `… --only S1` |
| `FigS2_iso_pairs` | BT.709 difference of pairs with almost equal lightness | `… --only S2` |
| `FigS3_brisque` | BRISQUE against the length of the weights and the clipped pixels | `python src/qualitative.py --only brisque` |
| `FigS4_landscapes` | The contrast score over the weights of two more images | `python src/paper_figures.py --only S4` |
| `FigS5_Cadik_examples`, `FigS6_Kodak_examples` | Examples chosen by a fixed rule | `python src/qualitative.py --only section6` |
| `FigS7_failures_Cadik`, `FigS8_failures_Kodak` | Images with the lowest gain over BT.709 | `python src/qualitative.py --only failures` |
| `FigS9_cue_bank`, `FigS10_list_size`, `FigS11_selector`, `FigS12_clipping_limit` | What the design choices change in the picture | `python src/qualitative.py --only ablations` |
| `FigS13_live_more` | More frames of the live runs | `python src/paper_figures.py --only S13` |
| `FigS14_all_weightings` | All 96 weightings applied to one image | `… --only S14` |

`paper_figures.py` writes to `figures/redrawn/`, `qualitative.py` to `results/QUAL/`. Figures 4, 6, 7, 8, S1, S2, S4 and S13 need only files of this repository.
The others need the image sets, and Fig. 5 and S9 to S12 also need `codebooks-3.0.0.zip` from Zenodo (or the ablation studies run again).
`Fig2_examples_picks.csv` and `Fig5_convex_affine_picks.csv` list the images that the fixed rule chose.
