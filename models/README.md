# The frozen method

| File | Content |
|---|---|
| `final_np.npz` | **The proposed method**: 96 weightings of R, G, B and the chroma cue (seed 0) |
| `lite_np.npz` | The variant without the chroma cue: 96 weightings of R, G, B (seed 0) |
| `final_s0_np.npz` … `final_s4_np.npz` | The same method learned with five seeds; they give the spread in the tables. `final_np.npz` is `final_s0_np.npz` |
| `lite_s0_np.npz` … `lite_s4_np.npz` | The same for the variant |
| `manifest.json`, `FROZEN.md` | Settings, checksums, date of the freeze |

Read a list:

```python
import numpy as np
z = np.load("models/final_np.npz")
print(z["cues"], z["protos_cues"].shape)     # names of the cues; 96 rows of weights, one column per cue
print(z["protos_cues"][0])                   # number 0 is BT.709
```

Every row adds up to 1. Weights may be negative. Made by `python src/freeze.py --study A3 --arm "K = 96" --lite` before any test image was scored.
