#!/usr/bin/env bash
# pi_3_power.sh -- one minute of continuous load per method and size (about 28 min).   bash scripts/pi_3_power.sh
. "$(dirname "${BASH_SOURCE[0]}")/pi_common.sh"
"$PY" src/pi_power_bench.py --images data/Color250_rgb --sizes 160,224,256,512 --duration 60 \
      --methods bt709,ours_fast,ours_lite_fast,lu_rt_brief_fast,cv2decolor
echo "Done: results/power"
