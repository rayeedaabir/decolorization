# pi_common.sh -- shared by the Raspberry Pi scripts; do not run it directly.
set -e
cd "$(dirname "${BASH_SOURCE[0]}")/.."
PY="$PWD/.venv/bin/python"
[ -x "$PY" ] || { echo "No .venv in $PWD: run  bash scripts/pi_1_setup.sh  first."; exit 1; }
W=models/final_np.npz
L=models/lite_np.npz
if command -v vcgencmd >/dev/null; then
  T="$(vcgencmd get_throttled)"; echo "$(vcgencmd measure_temp)  $T"
  [ "$T" = "throttled=0x0" ] || echo "WARNING: the Pi reports under-voltage or throttling since it was switched on. Use the 27 W supply and the cooler, restart, and run again."
fi
