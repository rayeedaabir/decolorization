#!/usr/bin/env bash
# pi_5_demo.sh -- the live camera demo, recorded; run it on the Pi's own desktop (a window opens).
#   bash scripts/pi_5_demo.sh                              USB camera usb:0
#   bash scripts/pi_5_demo.sh --cam usb:1                  another camera      --cam csi:0   Pi camera module
#   bash scripts/pi_5_demo.sh --rival cv2decolor           cv2decolor beside ours (slow)
#   bash scripts/pi_5_demo.sh --headless --frames 900      no window, for SSH
# Keys: 1 BT.709, 2 ours, 3 both, 4 all 96 weightings, p snapshot, f full screen, q quit.
. "$(dirname "${BASH_SOURCE[0]}")/pi_common.sh"
"$PY" src/live_demo.py --cam usb:0 --record "$@"
