# D19S -- Temporal smoothing on a clip with scene changes

_video_runtime.py; frozen model at 256 px wide; E = full metric per frame. 'Inside scenes' leaves out each change and the 15 frames after it. 'Followed' = the rule's choice equals the unsmoothed choice of the same frame. The scene clip is synthetic (make_scene_clip.py: development images, pan and zoom, added noise and exposure drift). Scene clip: 960 frames, 15 scene changes; the winner leads the runner-up by 0.111 (median) while a frame's scores span 67.3 (median). Demo clip: 924 frames, 0 scene changes; the winner leads the runner-up by 0.832 (median) while a frame's scores span 56.1 (median). Recorded clip: 2637 frames, 26 scene changes; the winner leads the runner-up by 0.0415 (median) while a frame's scores span 42.9 (median). Written 28 Dec 2026 06:34._

| clip | smoothing | switches_per_100_frames | switches_inside_scenes_per_100 | mean_E | changes_that_need_a_new_choice | frames_until_followed_median | frames_until_followed_max | never_followed | E_change_in_the_first_half_second |
|---|---|---|---|---|---|---|---|---|---|
| Scene clip | None (reference) | 19.19 | 18.26 | 0.8767 | 15 | 0 | 0 | 0 | 0 |
| Scene clip | EMA, alpha = 0.5 | 12.93 | 9.565 | 0.8763 | 15 | 2 | 7 | 0 | -0.0003301 |
| Scene clip | EMA, alpha = 0.8 | 8.863 | 5.797 | 0.8741 | 15 | 6 | 19 | 0 | 0.0001474 |
| Scene clip | Hysteresis, lead > 10 % of the frame's score range (D19's rule) | 0.7299 | 0.1449 | 0.8643 | 15 | 0 | 42 | 9 | 0.004428 |
| Scene clip | Hysteresis, lead > 0.025 | 12.41 | 10.58 | 0.877 | 15 | 0 | 1 | 0 | 0.0002957 |
| Scene clip | Hysteresis, lead > 0.05 | 10.22 | 8.551 | 0.8769 | 15 | 0 | 0 | 0 | 6.213e-05 |
| Scene clip | Hysteresis, lead > 0.1 | 7.925 | 6.522 | 0.8767 | 15 | 0 | 0 | 0 | 9.913e-05 |
| Demo clip | None (reference) | 1.95 | 1.948 | 0.9294 |  |  |  |  |  |
| Demo clip | EMA, alpha = 0.5 | 1.083 | 1.082 | 0.9294 |  |  |  |  |  |
| Demo clip | EMA, alpha = 0.8 | 0.6501 | 0.6494 | 0.9295 |  |  |  |  |  |
| Demo clip | Hysteresis, lead > 10 % of the frame's score range (D19's rule) | 0 | 0 | 0.9297 |  |  |  |  |  |
| Demo clip | Hysteresis, lead > 0.025 | 0.8667 | 0.8658 | 0.9294 |  |  |  |  |  |
| Demo clip | Hysteresis, lead > 0.05 | 0.8667 | 0.8658 | 0.9294 |  |  |  |  |  |
| Demo clip | Hysteresis, lead > 0.1 | 0.6501 | 0.6494 | 0.9295 |  |  |  |  |  |
| Recorded clip | None (reference) | 17.6 | 9.972 | 0.8923 | 26 | 0 | 0 | 0 | 0 |
| Recorded clip | EMA, alpha = 0.5 | 12.71 | 6.667 | 0.8949 | 25 | 1 | 11 | 0 | 0.007769 |
| Recorded clip | EMA, alpha = 0.8 | 8.346 | 3.305 | 0.8935 | 25 | 2 | 19 | 2 | 0.00279 |
| Recorded clip | Hysteresis, lead > 10 % of the frame's score range (D19's rule) | 0.569 | 0.2849 | 0.8602 | 25 | 2 | 75 | 11 | -0.04129 |
| Recorded clip | Hysteresis, lead > 0.025 | 9.105 | 3.761 | 0.8923 | 25 | 0 | 12 | 0 | 0.004102 |
| Recorded clip | Hysteresis, lead > 0.05 | 7.436 | 3.02 | 0.8924 | 25 | 0 | 12 | 0 | -0.0001944 |
| Recorded clip | Hysteresis, lead > 0.1 | 5.501 | 2.165 | 0.8891 | 25 | 0 | 13 | 3 | -0.003606 |
