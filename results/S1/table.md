# S1 -- Direct evidence of non-concavity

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
