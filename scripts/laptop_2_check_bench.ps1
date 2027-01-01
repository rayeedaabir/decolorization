# laptop_2_check_bench.ps1 -- same output as the PC? then the time per frame (about 15 min).
#   powershell -ExecutionPolicy Bypass -File scripts\laptop_2_check_bench.ps1
# Needs data\Color250_rgb and data\Kodak. Plugged in, every other program closed, hands off.
param([switch]$AllowBattery, [switch]$NoIdle)
. (Join-Path $PSScriptRoot "laptop_common.ps1")
if ($OnBattery -and -not $AllowBattery) { throw "On battery: plug the laptop in (or add -AllowBattery for a trial run)." }
Run device_check.py
$b = @("bench_pipeline.py", "--images", "data\Color250_rgb", "--model", $W, "--model-lite", $L)
$all = "bt709,cv2decolor,lu_rt,lu_rt_brief,lu_rt_brief_fast,ours,ours_fast,ours_lite,ours_lite_fast"
if (-not $NoIdle) { Write-Host "One minute of rest ..."; Start-Sleep -Seconds 60 }
Run @b --threads 1 --methods $all
Run @b --threads 1 --label laptop-sizes --sizes 256 512 1024 --n 50 --methods $all
Run @b --threads 0 --methods $all
Write-Host "Done. Next: laptop_3_clip.ps1 (video files) or laptop_4_demo.ps1 (camera)" -ForegroundColor Green
