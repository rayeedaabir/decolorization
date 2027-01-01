# Downstream diagnostics (post hoc)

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
