# D6 -- Oracle search

_oracle_study.py, 13 Dec 2026 22:34; 1670 development images, 256x256, full metric; cues R,G,B,CHROMA; every search keeps BT.709 if it scores higher. Agreement = within 0.002 E of the grid optimum. Time = one worker process, one thread._

| Oracle | Mean oracle E (± sd) | Time / image (s) | Agreement with grid (%) | Mean shortfall vs grid | p vs grid (Holm) | r |
|---|---|---|---|---|---|---|
| Dirichlet 150 + 50 hill-climb (used for the targets) | 0.8829 ± 0.0811 | 0.19 | 41.4 | 0.0049 | 8.3e-247 | -0.948 |
| Dirichlet 500 | 0.8799 ± 0.0830 | 0.37 | 26.6 | 0.0079 | 4.1e-266 | -0.986 |
| Dirichlet 2000 | 0.8830 ± 0.0811 | 1.46 | 40.4 | 0.0048 | 1.6e-263 | -0.981 |
| Dirichlet 2000 + 50 hill-climb | 0.8850 ± 0.0797 | 1.54 | 58.9 | 0.0028 | 1.3e-231 | -0.918 |
| Dense simplex grid, step 0.05 (reference truth) | 0.8878 ± 0.0775 | 2.79 | 100.0 | 0.0000 | — | — |
