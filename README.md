<img width="1919" height="1079" alt="image" src="https://github.com/user-attachments/assets/2e4ad1e9-6cc5-4abc-bf25-65d8c33b9ea7" /># Per-Image Cue Weighting for Real-Time Decolorization on Edge Devices

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22758732.svg)](https://doi.org/10.5281/zenodo.22758732)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)

Code, results and live demonstration of the article by [Rayeed A. Ahsan](#https://rayeedaabir.github.io/) and [Rashedur M. Rahman](#https://ece.northsouth.edu/people/rashedur-rahman/)
(North South University, Dhaka, Bangladesh).

A fixed formula such as BT.709 gives two colours of equal brightness the same grey, however different they look.
This method chooses **one of 96 linear weightings for each image**. A weighting combines red, green, blue and one
chroma cue, and its weights may be negative. The choice uses a published energy on 4,096 pixel pairs. It needs **no neural
network and no graphics card**, and runs in real time on a Raspberry Pi 5.

![Input, BT.709, the real-time method of Lu et al., and the proposed method](figures/Fig1_teaser.jpg)
*(a) Input. (b) BT.709: the red tulips almost vanish. (c) Real-time method of Lu et al. (d) Proposed method. E is the contrast score; higher is better.*

### **Contents:** 
* [Live demonstration](#live-demonstration)
* [Results](#results)
* [Quick start](#quick-start)
* [Which file does what](#which-file-does-what)
* [Repeat the experiments](#repeat-the-experiments)
* [Zenodo](#zenodo)
* [Citation](#citation)

## Live demonstration

![The webcam image, the chosen conversion, cv2.decolor, and the results of all 96 weightings](assets/all_96_weightings_live.png)
*One frame of the live run on the laptop. Left: camera image, the proposed method, and `cv2.decolor` of OpenCV. Right: the
same frame converted with each of the 96 weightings. P0 is BT.709. The yellow frame marks the one that the method chose.*

### Videos with cv2.decolor beside the proposed method

**PC (Ryzen 5 7600X)**

https://github.com/user-attachments/assets/50f741a3-e762-4d38-b416-ffa834d5a3eb

**Laptop (Ryzen 7 4700U)**

https://github.com/user-attachments/assets/f0244b63-61d2-448b-8d6c-33cc8a030044

**Raspberry Pi 5**

https://github.com/user-attachments/assets/3df521f8-a83f-41fa-9fd7-1982dc8dbb4d

**Raspberry Pi 5 and its screen, filmed with a phone**

https://github.com/user-attachments/assets/0ba8ceb0-4ff4-4ed6-8227-8168dab5e189

### Videos without cv2.decolor

`cv2.decolor` slows the whole view down. These runs show the speed without it.

**PC**

https://github.com/user-attachments/assets/17628013-d3c6-40b9-82b0-9efb41505836

**Laptop**

https://github.com/user-attachments/assets/7b9cf2ce-885f-410a-87e0-f9cfa1d730cd

**Raspberry Pi 5**

https://github.com/user-attachments/assets/0d67e599-edb0-4368-b715-30a80fb800f7

**Raspberry Pi 5 and its screen, filmed with a phone**

https://github.com/user-attachments/assets/c5154166-55e3-47c7-982c-b94b6f3ac519

The same videos in better quality, and the time of every frame of the screen recordings, are in [Zenodo](https://doi.org/10.5281/zenodo.22758732).

[Contents](#contents)

## Results

Mean contrast score E on three test sets that were not used in development (higher is better), and time per frame for 256×256 pixels
on one processor thread (median):

| Method | E Color250 | E Čadík | E Kodak-24 | PC (ms) | Laptop (ms) | Raspberry Pi 5 (ms) |
|---|---|---|---|---|---|---|
| **Proposed** | **0.878** | **0.882** | **0.883** | 3.1 | 5.9 | 10.6 |
| **Proposed, RGB only** (no chroma cue) | 0.868 | 0.874 | 0.874 | 1.6 | 3.0 | 4.6 |
| GPEP/COPD 2026 (authors' code) | 0.863 | 0.852 | 0.862 | 5.8 | – | – |
| Lu et al. 2012, real-time (brief) | 0.846 | 0.834 | 0.835 | 1.2 | 2.3 | 3.5 |
| DeColorful-Net, expert A (authors' code) | 0.817 | 0.737 | 0.815 | 2,074.1 | – | – |
| `cv2.decolor` of OpenCV | 0.807 | 0.808 | 0.779 | 67.2 | 118.6 | 163.1 |
| BT.709 | 0.783 | 0.684 | 0.799 | 0.61 | 1.6 | 1.4 |

Sources: [`results/TEST/`](results/TEST), [`results/DEVICES/latency.csv`](results/DEVICES/latency.csv). GPEP/COPD and
DeColorful-Net were timed on the PC only. All tables: [`results/ALL_TABLES.md`](results/ALL_TABLES.md).

**Where the method is worse.** It clips more pixels to black or white, has worse no-reference quality scores (NIQE, BRISQUE), and lowers the
recognition accuracy on Flowers-102 by 9 to 13 percentage points against BT.709. When the fidelity part of E compares neighbouring
pixels, it has no significant lead over the closest competitors.

![Seven images and their conversions](figures/Fig2_examples.jpg)
*Seven Color250 images. (a) Chosen to show different colours. (b) Chosen by a fixed rule: 90th percentile, median and 10th percentile of
the lead of the proposed method.*

| Overview of the method | Time per frame against image size |
|---|---|
| ![Overview](figures/Fig3_overview.jpg) | ![Time per frame](figures/Fig7_latency.png) |

All figures of the article and its supplement are in [`figures/`](figures).

[Contents](#contents)

## Quick start

```bash
git clone https://github.com/rayeedaabir/decolorization.git
cd decolorization
pip install numpy opencv-python
python src/pi_decolor.py --self-test --weights models/final_np.npz
```

Convert your own picture:

```python
# save as try_it.py in the repository folder and run:  python try_it.py
import sys
sys.path.insert(0, "src")
import cv2
from pipeline import Decolorizer

# models/lite_np.npz is the faster variant without the chroma cue
dec = Decolorizer.load("models/final_np.npz", fast=True)
rgb = cv2.cvtColor(cv2.imread("input.jpg"), cv2.COLOR_BGR2RGB)
gray = dec(rgb)          # height x width, values from 0 to 1
cv2.imwrite("output.png", (gray * 255).round().astype("uint8"))
print("weighting", dec.last_prototype, "  R, G, B, chroma =", dec.w[dec.last_prototype].round(3))
```

Live with a webcam (keys: `1` BT.709, `2` ours, `3` both, `4` all 96 weightings, `p` snapshot, `q` quit):

```bash
pip install pillow psutil
python src/live_demo.py --cam usb:0
python src/live_demo.py --cam usb:0 --rival cv2decolor --record
```

[Contents](#contents)

## Which file does what

| Folder | Content | Directions |
|---|---|---|
| [`src/`](src) | 55 Python files: method, experiments, demo, tables and figures | **[src/README.md](src/README.md): what each file does and how to run it** |
| [`scripts/`](scripts) | Scripts that run many steps in order on the PC, the laptop and the Raspberry Pi | [scripts/README.md](scripts/README.md) |
| [`models/`](models) | The frozen lists of 96 weightings | [models/README.md](models/README.md) |
| [`splits/`](splits) | Development images, excluded test images, recognition splits (file names only) | [data/README.md](data/README.md) |
| [`data/`](data) | Where to get the image sets and where to put them (the images are not included) | [data/README.md](data/README.md) |
| [`artifacts/targets/`](artifacts/targets) | Best weighting of every development image | |
| [`results/`](results) | Result files behind every table and figure | [results/README.md](results/README.md) |
| [`figures/`](figures) | All figures (reduced size) | [figures/README.md](figures/README.md) |
| [`assets/`](assets) | Pictures of this page, camera frames of Fig. 8 and Fig. S13 | |

[Contents](#contents)

## Repeat the experiments

```bash
pip install -r requirements.txt
python src/test_m2.py       # 76 self-tests, about 3 minutes, no image sets needed
```

The experiments used Python 3.14.5 on Windows 11. For a graphics card, install the CUDA build of PyTorch first.

1. Get the image sets: [data/README.md](data/README.md).
2. Run the steps. On Windows, one script does everything in order and writes a log for each step:

   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase A
   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase B
   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase C
   ```

   Phase A is the design on development images (about 8 h), phase B the frozen method on the test sets (about 6 h), and phase C holds later additions that do not
   change the method (about 6 h). On other systems, run the Python files of [src/README.md](src/README.md) one by one; `run_all.ps1` shows the order and the arguments.
3. `python src/paper_tables.py` collects all tables in `results/ALL_TABLES.md`, and `python src/paper_figures.py` draws the figures.

The times are for a Ryzen 5 7600X with an RTX 4060. The graphics card is needed only for the learned selectors of the ablation studies and for the recognition
test. Seeds are fixed. Times per frame depend on the machine.

[Contents](#contents)

## Zenodo

[10.5281/zenodo.22758732](https://doi.org/10.5281/zenodo.22758732) always leads to the newest version. Besides this repository, it holds
the results of every single run, the lists of the ablation studies, the figures at full resolution, the Kodak images converted by every method that we
ran, all logs, and the videos.

Releases before version 3 hold a discarded experiment.

## Citation

```bibtex
@software{ahsan_decolorization,
  title     = {Per-Image Cue Weighting for Real-Time Decolorization on Edge Devices: code, lists of weightings and results},
  author    = {Ahsan, Rayeed Aabir and Rahman, Rashedur Mohammad},
  version   = {3.0.0},
  publisher = {Zenodo},
  year      = {2027},
  doi       = {10.5281/zenodo.22758732}
}
```

## License

The code is under the [MIT License](LICENSE). Our figures, photos and videos are under CC BY 4.0. The image
sets and the images from them that the figures show belong to their authors. The energy and the
real-time method in `src/lu_rt.py` are our reimplementation of Lu, Xu and Jia, "Real-time contrast preserving decolorization", SIGGRAPH Asia 2012 Technical Briefs,
[doi:10.1145/2407746.2407780](https://doi.org/10.1145/2407746.2407780). The code of GPEP/COPD and DeColorful-Net is not included.

[Top](#contents)
