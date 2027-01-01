# Frozen configuration

Frozen on: 2026-12-14 06:16
Method: the configuration of arm 'K = 96' of study A3 (ablate.py), codebook refitted on all 1670 development images; selection by Lu et al.'s energy (lu_brief), no neural network
Development result of that arm (held-out images, 5 seeds): E 0.902397, gain vs BT.709 7.45964 %
Deployed file: models/final_np.npz (= seed 0), sha256 9ca29e074b74
Prototypes: K = 96 (92 with a weight outside [0, 1]); codebook artifacts/codebooks/cb_rgbc_kmeans_k96_s0_c5171d13cf.npz
Lite variant (RGB only): models/lite_np.npz (= seed 0), sha256 6d26ba4a6132
Lite variant, development result: not measured at K = 96; nearest measured arm 'RGB only (A2's twin)' (K = 64), E 0.898614
Development pool: 1670 images (key cfb98594ff); test images used: 0
Settings not used by this method (no network is trained; they stay only because the configuration key includes them): selector, thumb, patch, dim, depth, heads, formulation, target, temp, loss, lr, epochs, bs, aug, infer

| Setting | Value |
|---|---|
| cues | R,G,B,CHROMA |
| targets | None |
| constraint | affine |
| screen | q5_2500 |
| cb_method | kmeans |
| K | 96 |
| bt709 | True |
| drop_nearest | False |
| selector | vit |
| thumb | 128 |
| patch | 16 |
| dim | 64 |
| depth | 3 |
| heads | 4 |
| formulation | select |
| target | soft |
| temp | 0.02 |
| loss | kl |
| lr | 0.0003 |
| epochs | 60 |
| bs | 16 |
| aug | none |
| infer | argmax |
| precision | float64 |
| virtual | lu_brief |
