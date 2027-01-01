#!/usr/bin/env bash
# pi_2_check_bench.sh -- same output as the PC? then the time per frame (about 30 min).   bash scripts/pi_2_check_bench.sh
# Needs data/Color250_rgb and data/Kodak. 27 W supply, cooler on, browser and other programs closed.
. "$(dirname "${BASH_SOURCE[0]}")/pi_common.sh"
"$PY" src/device_check.py
ALL=bt709,cv2decolor,lu_rt,lu_rt_brief,lu_rt_brief_fast,ours,ours_fast,ours_lite,ours_lite_fast
B=(src/bench_pipeline.py --images data/Color250_rgb --model "$W" --model-lite "$L" --methods "$ALL")
echo "One minute of rest ..."; sleep 60
"$PY" "${B[@]}" --threads 1
"$PY" "${B[@]}" --threads 1 --label pi5-sizes --sizes 256 512 1024 --n 50
"$PY" "${B[@]}" --threads 0
echo "Done. Next:  bash scripts/pi_3_power.sh"
