# laptop_3_clip.ps1 -- the method on video files, without a window: every .mp4 in data\clips (about 5 min each).
#   powershell -ExecutionPolicy Bypass -File scripts\laptop_3_clip.ps1
. (Join-Path $PSScriptRoot "laptop_common.ps1")
if ($OnBattery) { Write-Warning "on battery: these runs show battery-mode speed" }
foreach ($c in Get-ChildItem -LiteralPath "data\clips" -Filter *.mp4) {
    $clip = "file:data\clips\$($c.Name)"
    # every frame once at 256 px, cv2decolor beside ours; then the file in real time, as a camera would deliver it
    Run live_demo.py --cam $clip --proc 256 --headless --record --rival cv2decolor
    Run live_demo.py --cam $clip --file-mode realtime --headless --record
}
Write-Host "Done: results\live" -ForegroundColor Green
