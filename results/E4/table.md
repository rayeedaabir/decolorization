# E4 -- Agreement of the metrics with people (Cadik 2008)

_e4_human.py, 16 Dec 2026 20:54; 24 images x 7 conversions; published paired-comparison scores (59 + 60 subjects in the raw data); metrics at native resolution, same code as evaluate_test.py._

## Accuracy (colour original shown)

| Metric | Mean Kendall tau [95 % CI] | Mean Spearman rho | p (Holm) | Best conversion agrees (% of images) | Pooled tau-a | Images |
|---|---|---|---|---|---|---|
| E (tau 1-40) | 0.194 [0.044, 0.341] | 0.274 | 0.067 | 4.2 | 0.194 | 24 |
| CCPR (tau 1-40) | 0.183 [0.032, 0.325] | 0.251 | 0.067 | 12.5 | 0.183 | 24 |
| CCPR-iso (dL* <= 2) | -0.218 [-0.401, -0.024] | -0.256 | 0.067 | 8.3 | -0.218 | 24 |
| CCFR (tau 1-40) (suppl.) | 0.179 [0.082, 0.270] | 0.241 | 0.013 | 8.3 | 0.179 | 24 |
| E (tau 1-15) (suppl.) | 0.250 [0.119, 0.373] | 0.321 | 0.013 | 12.5 | 0.250 | 24 |
| E (tau 5-40) (suppl.) | 0.198 [0.048, 0.345] | 0.280 | 0.062 | 4.2 | 0.198 | 24 |
| NIQE (sign flipped) (suppl.) | 0.032 [-0.075, 0.143] | 0.045 | 1.000 | 8.3 | 0.032 | 24 |
| BRISQUE (sign flipped) (suppl.) | 0.036 [-0.095, 0.171] | 0.073 | 1.000 | 8.3 | 0.036 | 24 |

Holm correction within this experiment: over E, CCPR and CCPR-iso (the main metrics), and separately over the supplementary rows.

## Preference (no reference)

| Metric | Mean Kendall tau [95 % CI] | Mean Spearman rho | p (Holm) | Best conversion agrees (% of images) | Pooled tau-a | Images |
|---|---|---|---|---|---|---|
| E (tau 1-40) | 0.198 [0.071, 0.325] | 0.277 | 0.032 | 16.7 | 0.198 | 24 |
| CCPR (tau 1-40) | 0.163 [0.032, 0.294] | 0.234 | 0.083 | 8.3 | 0.163 | 24 |
| CCPR-iso (dL* <= 2) | -0.159 [-0.325, 0.012] | -0.188 | 0.083 | 16.7 | -0.159 | 24 |
| CCFR (tau 1-40) (suppl.) | 0.247 [0.121, 0.374] | 0.308 | 0.015 | 12.5 | 0.246 | 24 |
| E (tau 1-15) (suppl.) | 0.214 [0.095, 0.329] | 0.308 | 0.021 | 12.5 | 0.214 | 24 |
| E (tau 5-40) (suppl.) | 0.202 [0.075, 0.329] | 0.278 | 0.032 | 16.7 | 0.202 | 24 |
| NIQE (sign flipped) (suppl.) | 0.052 [-0.060, 0.163] | 0.058 | 0.526 | 4.2 | 0.052 | 24 |
| BRISQUE (sign flipped) (suppl.) | 0.079 [-0.056, 0.214] | 0.116 | 0.526 | 4.2 | 0.079 | 24 |

Holm correction within this experiment: over E, CCPR and CCPR-iso (the main metrics), and separately over the supplementary rows.

Reference: Kendall tau between the two human experiments, mean over images 0.734 [0.651, 0.810].
Published rows matched to images from the raw answers: lowest r = 0.9995, highest r of any other row = 0.9761 (mapping.csv).
Incomplete answer files (kept; unanswered pairs add nothing): no_ref-preference/04/kodim03_pairs.csv (14 of 21 pairs unanswered).

