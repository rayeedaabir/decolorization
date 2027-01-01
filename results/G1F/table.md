# G1F -- leave-one-source-out, the frozen method (post hoc)

_generalize.py, 28 Dec 2026 06:33; seeds [0, 1, 2, 3, 4]; 256x256, full metric. Out-of-source E = mean over seeds per image, then over images. In-source vs out-of-source is paired on the images that were held out in the usual split._

| Held-out source (n) | Trained on | BT.709 E | Best single E | Realized E out-of-source (± sd seeds) | Realized E in-source (paired) | Drop (in - out) [p] | Ceiling E | Oracle E | Share of oracle gain kept | p vs BT.709 (Holm) | r | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| UCM (420) | AID+DIV2K | 0.8665 | 0.8817 | 0.9095 ± 0.0012 | 0.9093 (n=322) | +0.0020 [1.0e-06] | 0.9169 | 0.9190 | 81.9 % | 4.4e-54 | 0.872 | yes |
| AID (450) | UCM+DIV2K | 0.8186 | 0.8595 | 0.8912 ± 0.0006 | 0.8930 (n=332) | +0.0012 [0.002] | 0.9003 | 0.8993 | 89.9 % | 2.1e-69 | 0.960 | yes |
| DIV2K (800) | UCM+AID | 0.8342 | 0.8545 | 0.8994 ± 0.0002 | 0.9022 (n=611) | +0.0009 [0.029] | 0.9076 | 0.9108 | 85.1 % | 2.6e-130 | 0.993 | yes |
