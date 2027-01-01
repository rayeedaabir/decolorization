# EQUIV_LU -- Lu RT (brief text) through fastpath.py against lu_rt.py

_equivalence.py, 28 Dec 2026 05:10. Rule: same prototype on every image and a grey difference of at most 1e-09. **PASSED** (3192 comparisons, 0 outside the rule)._

| Images | Images (n) | Frozen files | Comparisons | Different picks | Largest grey difference | 8-bit pixels that differ |
|---|---|---|---|---|---|---|
| Development images, 256 x 256 | 1670 | 1 | 1670 | 0 | 3.3e-16 | 1097531 |
| Color250 (test), native resolution | 250 | 1 | 250 | 0 | 3.3e-16 | 148374 |
| Color250 (test), 256 x 256 | 250 | 1 | 250 | 0 | 3.3e-16 | 72370 |
| Cadik (test), native resolution | 25 | 1 | 25 | 0 | 2.2e-16 | 1998 |
| Cadik (test), 256 x 256 | 25 | 1 | 25 | 0 | 2.2e-16 | 6757 |
| Kodak-24 (test), native resolution | 24 | 1 | 24 | 0 | 2.2e-16 | 32472 |
| Kodak-24 (test), 256 x 256 | 24 | 1 | 24 | 0 | 3.3e-16 | 5840 |
| demo_clip_640.mp4, 256 px wide | 924 | 1 | 924 | 0 | 2.2e-16 | 9763 |

Lu RT's weights are multiples of 0.1, so a grey value often lies exactly between two 8-bit levels; there the last bit of the arithmetic decides, which is why 8-bit pixels differ by one level although the greys agree to 1e-15.
