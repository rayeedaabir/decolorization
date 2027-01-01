# laptop_4_demo.ps1 -- the live webcam demo, recorded (works on a PC as well).
#   powershell -ExecutionPolicy Bypass -File scripts\laptop_4_demo.ps1                 # camera usb:0
#   ... -Probe               only measure what the camera delivers (10 s)
#   ... -Cam usb:1           another camera (a USB camera is often usb:1, because usb:0 is the built-in one)
#   ... -Rival cv2decolor    cv2decolor beside ours (slow)      ... -Lite      the RGB-only variant
#   ... -Layout row          one strip instead of a full screen ... -NoRecord  no video
# Keys: 1 BT.709, 2 ours, 3 both, 4 all 96 weightings, p snapshot, f full screen, q quit.
param([string]$Cam = "usb:0", [string]$Rival = "", [ValidateSet("auto", "row", "grid")][string]$Layout = "auto",
      [switch]$Lite, [switch]$NoRecord, [switch]$Probe, [int]$Seconds = 10)
. (Join-Path $PSScriptRoot "laptop_common.ps1")
if ($Probe) { Run cam_probe.py --cam $Cam --seconds $Seconds; return }
$x = @("live_demo.py", "--cam", $Cam, "--layout", $Layout, "--weights", $(if ($Lite) { $L } else { $W }))
if (-not $NoRecord) { $x += "--record" }
if ($Rival -ne "") { $x += @("--rival", $Rival) }
Run @x
