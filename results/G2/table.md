# G2 -- per-dataset gap to the oracle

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
