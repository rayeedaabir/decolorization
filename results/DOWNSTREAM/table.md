# Downstream recognition

_downstream.py, 26 Dec 2026 01:30. Test accuracy (%) at the best-validation epoch, mean ± sd over seeds; delta = Proposed - other (percentage points); p = paired t over seeds, Holm over this table; p per picture = Wilcoxon on each test picture's share of seeds classified correctly, Holm over this table._

| Dataset | Classifier | RGB (colour ref.) | BT.709 | cv2decolor | Lu RT | Proposed | delta vs BT.709 | p over seeds (Holm) | p per picture (Holm) | delta vs cv2decolor | p over seeds (Holm) | p per picture (Holm) | delta vs Lu RT (code) | p over seeds (Holm) | p per picture (Holm) | Seeds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| UCM | MobileNetV3-Large | 95.94 ± 1.18 | 95.81 ± 1.44 | 94.92 ± 0.81 | 96.06 ± 0.76 | 96.06 ± 1.45 | +0.25 | 1.000 | 1.000 | +1.14 | 1.000 | 0.430 | +0.00 | 1.000 | 1.000 | 5 |
| UCM | ResNet-18 | 94.92 ± 1.08 | 92.76 ± 2.13 | 93.08 ± 1.22 | 91.56 ± 2.44 | 92.89 ± 1.39 | +0.13 | 1.000 | 1.000 | -0.19 | 1.000 | 1.000 | +1.33 | 1.000 | 0.540 | 5 |
| AID | MobileNetV3-Large | 94.46 ± 0.57 | 92.40 ± 0.55 | 91.40 ± 0.89 | 92.36 ± 0.81 | 91.73 ± 0.37 | -0.67 | 0.714 | 0.165 | +0.33 | 1.000 | 1.000 | -0.63 | 1.000 | 0.165 | 5 |
| AID | ResNet-18 | 91.33 ± 0.98 | 89.24 ± 1.10 | 87.83 ± 0.97 | 88.22 ± 0.72 | 88.44 ± 0.96 | -0.80 | 1.000 | 0.308 | +0.61 | 1.000 | 1.000 | +0.23 | 1.000 | 1.000 | 5 |
| Flowers102 | MobileNetV3-Large | 85.24 ± 0.73 | 75.16 ± 1.78 | 72.72 ± 2.11 | 74.55 ± 2.72 | 65.87 ± 2.13 | -9.29 | 0.015 | 6.2e-111 | -6.85 | 0.082 | 1.1e-64 | -8.67 | 0.078 | 1.2e-100 | 5 |
| Flowers102 | ResNet-18 | 83.48 ± 1.01 | 75.90 ± 1.90 | 73.40 ± 1.98 | 74.91 ± 2.28 | 63.24 ± 1.32 | -12.66 | 0.002 | 6.4e-197 | -10.16 | 0.013 | 2.4e-134 | -11.67 | 0.001 | 2.5e-166 | 5 |
