# S7 -- Efficiency profiling

_video_runtime.py; frozen model 9ca29e074b74; 256x256 frames from data/Color250_rgb (8 images cycled), one CPU thread, median / p95 of 100 calls after 10 warm-up; peak memory by tracemalloc (numpy buffers); MACs counted analytically and approximately (per-pixel arithmetic; ViT exactly: patch embedding, attention, MLP, head; Lu's energy: CIELab of the sampled pixels, cue differences times prototypes, the energy per pair and prototype). Stages 1-3 are nested (each includes the one before). Written 16 Dec 2026 21:11._

| stage | MACs | peak_memory_MB | output_buffer_MB | t_med_ms | t_p95_ms | note | share_of_total_pct |
|---|---|---|---|---|---|---|---|
| Colour conversion (sRGB -> a*b*) | 1114112 | 6.489 |  | 3.804 | 4.218 | LUT gamma, 3x3 matrix, cube root, a*/b* | 36.69 |
| Chroma axis (covariance + eigenvector + projection) | 1572864 | 6.489 | 0.5243 | 4.236 | 4.677 | includes the conversion | 40.86 |
| Normalisation (full chroma cue) | 1769472 | 6.489 | 0.5243 | 4.334 | 4.646 | full chroma cue incl. min-max | 41.8 |
| Selection (Lu's energy over every prototype) | 4857856 | 6.723 | 0.000768 | 4.403 | 4.576 | 4096 pixel pairs x 96 prototypes | 42.46 |
| Cue bank (every cue the codebook uses) |  | 8.062 | 2.097 | 5.246 | 5.627 | R+G+B+CHROMA | 50.59 |
| Fusion | 262144 | 2.623 | 0.5243 | 0.3389 | 0.4516 | weighted sum + clip | 3.269 |
| Total (whole frame) |  | 8.821 | 0.5243 | 10.37 | 11.06 | cue bank + selection + fusion | 100 |
