# G1 -- leave-one-source-out

_generalize.py, 13 Dec 2026 21:50; seeds [0, 1, 2, 3, 4]; 256x256, full metric. Out-of-source E = mean over seeds per image, then over images. In-source vs out-of-source is paired on the images that were held out in the usual split._

| Held-out source (n) | Trained on | BT.709 E | Best single E | Realized E out-of-source (± sd seeds) | Realized E in-source (paired) | Drop (in - out) [p] | Ceiling E | Oracle E | Share of oracle gain kept | p vs BT.709 (Holm) | r | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| UCM (420) | AID+DIV2K | 0.8665 | 0.8656 | 0.8722 ± 0.0044 | 0.8783 (n=322) | +0.0080 [8.3e-12] | 0.8919 | 0.8974 | 18.2 % | 0.201 | 0.072 | NO |
| AID (450) | UCM+DIV2K | 0.8186 | 0.8358 | 0.8474 ± 0.0039 | 0.8577 (n=332) | +0.0061 [1.5e-08] | 0.8666 | 0.8720 | 54.0 % | 6.2e-35 | 0.676 | yes |
| DIV2K (800) | UCM+AID | 0.8342 | 0.8317 | 0.8499 ± 0.0027 | 0.8676 (n=611) | +0.0171 [1.7e-39] | 0.8727 | 0.8814 | 33.2 % | 1.5e-28 | 0.455 | yes |
