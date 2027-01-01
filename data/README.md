# Image sets (not included)

The image sets belong to their authors. Download them from the pages below, follow their terms, and arrange them like this:

```
data/
├── Color250/images/             as downloaded: 250 colour images and the results of six methods (<number>_1 … <number>_6)
├── Color250_rgb/                made by prep_datasets.py: the 250 colour images
├── Cadik/                       as downloaded: one folder per image, with the results of seven methods
├── Cadik_rgb/                   made by prep_datasets.py: the 25 colour images
├── Cadik_study/                 the two zip files with the answers of the observers ("Experimental data", "Experimental results")
├── Kodak/                       kodim01.png … kodim24.png
├── DIV2K/DIV2K_train_HR/        0001.png … 0800.png
├── UCM/Images/<class>/          UC Merced, 21 classes
├── AID/data/<class>/            AID, 30 classes
├── Flowers102/<class>/          made by prep_flowers.py (downloads the set)
└── clips/                       your own videos for the tests on video
```

```bash
python src/prep_datasets.py --cadik data/Cadik --color250 data/Color250/images
python src/prep_flowers.py --out data/Flowers102
```

| Set | Used for | Source |
|---|---|---|
| Color250 | test | Lu, Xu & Jia 2014, [doi:10.1007/s11263-014-0732-6](https://doi.org/10.1007/s11263-014-0732-6), [project page](https://www.cse.cuhk.edu.hk/~leojia/projects/decolorization/index.htm) |
| Čadík | test, agreement with observers | Čadík 2008, [doi:10.1111/j.1467-8659.2008.01319.x](https://doi.org/10.1111/j.1467-8659.2008.01319.x), [project page](https://cadik.posvete.cz/color_to_gray_evaluation/) |
| Kodak | test | [r0k.us/graphics/kodak](https://r0k.us/graphics/kodak/) |
| DIV2K, training images | development | Agustsson & Timofte 2017, [doi:10.1109/CVPRW.2017.150](https://doi.org/10.1109/CVPRW.2017.150), [project page](https://data.vision.ee.ethz.ch/cvl/DIV2K/) |
| UC Merced | development, recognition | Yang & Newsam 2010, [doi:10.1145/1869790.1869829](https://doi.org/10.1145/1869790.1869829) |
| AID | development, recognition | Xia et al. 2017, [doi:10.1109/TGRS.2017.2685945](https://doi.org/10.1109/TGRS.2017.2685945) |
| Flowers-102 | recognition | Nilsback & Zisserman 2008, [doi:10.1109/ICVGIP.2008.47](https://doi.org/10.1109/ICVGIP.2008.47) |

## What needs which set

| To run | You need |
|---|---|
| The method, the live demo, the self-tests, the tables | nothing |
| `evaluate_test.py`, `bench_pipeline.py`, `device_check.py` | Color250, Čadík, Kodak |
| `ablate.py`, `freeze.py` and the other design studies | DIV2K, UC Merced, AID |
| `downstream.py`, `downstream_posthoc.py` | UC Merced, AID, Flowers-102 |
| `e4_human.py` | Čadík and the two zip files of his study |

## Code of other authors (not included)

`external_methods.py` runs two published methods with their own code. Put the downloads in a folder `external/` in the repository; the folder names do not matter.

- GPEP/COPD: [doi:10.5281/zenodo.20184382](https://doi.org/10.5281/zenodo.20184382)
- DeColorful-Net: [github.com/seunghyuns98/Decolorization](https://github.com/seunghyuns98/Decolorization), with the two weight files from its page

## Splits

`splits/` holds file names only: `dev_pool.txt` (the 1,670 development images), `exclude_test_benchmarks.txt` (pixel hashes of the test images, which no script may train on), and
`downstream_<set>_s<seed>.json` (training, validation and test images of the recognition test). `build_splits.py` makes them.

## Videos

The video tests (`video_runtime.py`) used three clips. `make_scene_clip.py` makes `scene_clip_640.mp4` again from DIV2K images. The other two are recordings
of one of the authors. They are not published, because one of them shows flashing light. Any video works instead.
