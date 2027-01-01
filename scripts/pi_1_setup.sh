#!/usr/bin/env bash
# pi_1_setup.sh -- once: makes .venv and installs what is missing (about 5 min).   bash scripts/pi_1_setup.sh
# Works on any Linux computer. No PyTorch: the method runs with NumPy and OpenCV.
set -e
cd "$(dirname "${BASH_SOURCE[0]}")/.."
[ -d .venv ] || python3 -m venv --system-site-packages .venv      # system packages: picamera2 stays usable
PY="$PWD/.venv/bin/python"
for m in numpy:numpy cv2:opencv-python PIL:pillow psutil:psutil; do
  if "$PY" -c "import ${m%%:*}" 2>/dev/null; then echo "have ${m##*:}"; else "$PY" -m pip install "${m##*:}"; fi
done
"$PY" src/device.py
"$PY" src/pi_decolor.py --self-test --weights models/final_np.npz
"$PY" -c "import sys,platform,numpy,cv2,PIL,psutil; print(platform.platform(), sys.version.split()[0], numpy.__version__, cv2.__version__, PIL.__version__, psutil.__version__)"
echo "Setup done. Next:  bash scripts/pi_2_check_bench.sh  or  bash scripts/pi_5_demo.sh"
