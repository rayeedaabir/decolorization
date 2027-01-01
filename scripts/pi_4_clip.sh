#!/usr/bin/env bash
# pi_4_clip.sh -- the method on video files, without a window: every .mp4 in data/clips (about 10 min each).   bash scripts/pi_4_clip.sh
. "$(dirname "${BASH_SOURCE[0]}")/pi_common.sh"
for c in data/clips/*.mp4; do
  "$PY" src/live_demo.py --cam "file:$c" --proc 256 --headless --record --rival cv2decolor
  "$PY" src/live_demo.py --cam "file:$c" --file-mode realtime --headless --record
done
echo "Done: results/live"
