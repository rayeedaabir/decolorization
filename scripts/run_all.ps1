# run_all.ps1 -- every experiment of the article in its order, with the exact arguments; one log file per step.
# Windows PowerShell, from any folder. On other systems read it as the list of commands: each step is one Python script in src\.
#
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase A        # before the method is frozen
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase B        # the frozen method, test sets scored once
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase C        # additions after Phase B (the method is not changed)
#   ... -Phase A -From D9              start Phase A at step D9 (finished runs are read back anyway)
#   ... -Phase A -Only D14,A2,tables   run only the named steps
#
# Phase A (no test image is used): self-test, the reference model REF, the ablation studies D1-D18, D21q and D23, the combined
#   studies A2 and A3, generalization G1 and the development rows of G2, the search D6, the shape of the E-score S1/S2,
#   the resolution of the chroma cue D20.
# Freeze (between A and B):  python src\freeze.py --study A3 --arm "K = 96" --lite
#   models\ already holds the result; freeze.py refuses to overwrite it without --force.
# Phase B: the three test sets, the observer study E4, G2 on the test sets, smoothing D19, the profile S7, recognition, timing.
# Phase C: check of the faster code (EQUIV), official code of GPEP/COPD and DeColorful-Net (EXTERNAL, TEST), example pictures
#   (QUAL), facts about the test sets (TESTDIAG), G1 for the frozen method, smoothing on clips with scene changes (D19S),
#   timing, then the further recognition runs (post hoc; long, on the graphics card).
#   Leave the PC alone until "QUIET PART DONE" appears: the timing steps come early.
#
# The results in results\ are complete. A step writes over its own folder in results\, so work on a copy if you want to compare.
# Every step writes logs\<step>.log and a line in logs\RUN_SUMMARY.md. A failed step is recorded and the run continues.
param([ValidateSet("A", "B", "C")][string]$Phase = "A",
      [string]$From = "",
      [string[]]$Only = @(),
      [string]$Clip = "data\clips\demo_clip_640.mp4",
      [string]$Python = "")
$ErrorActionPreference = "Continue"
$repo = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repo
$py = if ($Python -ne "") { $Python } elseif (Test-Path -LiteralPath (Join-Path $repo ".venv\Scripts\python.exe")) { Join-Path $repo ".venv\Scripts\python.exe" } else { "python" }
if (-not (Get-Command $py -ErrorAction SilentlyContinue)) { throw "Python not found: $py (make .venv or use -Python)" }
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONUTF8 = "1"                      # UTF-8 for every file and for the console
$env:PYTHONIOENCODING = "utf-8"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$logs = Join-Path $repo "logs"
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$summary = Join-Path $logs "RUN_SUMMARY.md"
if (-not (Test-Path -LiteralPath $summary)) {
    "| Step | Status | Started | Minutes | Log |`n|---|---|---|---|---|" | Out-File -FilePath $summary -Encoding utf8
}

# record of the environment (versions, device)
$sys = Join-Path $logs ("system_phase{0}_{1}.txt" -f $Phase, (Get-Date -Format "yyyyMMdd_HHmm"))
"Phase $Phase started $(Get-Date -Format 'yyyy-MM-dd HH:mm')" | Out-File -FilePath $sys -Encoding utf8
& $py src\device.py 2>&1 | ForEach-Object { "$_" } | Out-File -FilePath $sys -Append -Encoding utf8
& $py -m pip freeze 2>&1 | ForEach-Object { "$_" } | Out-File -FilePath $sys -Append -Encoding utf8

$script:started = ($From -eq "")
$script:only = @($Only | ForEach-Object { $_ -split "," } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$script:failed = @()
function Step([string]$name, [string[]]$pyargs) {
    if ($script:only.Count -gt 0 -and -not ($script:only -contains $name)) { Write-Host "skip $name"; return }
    if (-not $script:started) {
        if ($name -eq $From) { $script:started = $true } else { Write-Host "skip $name"; return }
    }
    $log = Join-Path $logs "$name.log"
    $t0 = Get-Date
    Write-Host "`n=== $name  ($($t0.ToString('dd MMM HH:mm'))) ===" -ForegroundColor Cyan
    "=== $name  $($t0.ToString('yyyy-MM-dd HH:mm:ss'))  python src\$($pyargs -join ' ')" | Out-File -FilePath $log -Encoding utf8
    $rest = @($pyargs | Select-Object -Skip 1)
    & $py (Join-Path "src" $pyargs[0]) @rest 2>&1 | ForEach-Object { $line = "$_"; Write-Host $line; $line } | Out-File -FilePath $log -Append -Encoding utf8
    $code = $LASTEXITCODE
    $min = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    $status = if ($code -eq 0) { "ok" } else { "FAILED (exit $code)" }
    if ($code -ne 0) { $script:failed += $name }
    "| $name | $status | $($t0.ToString('dd MMM HH:mm')) | $min | logs\$name.log |" | Out-File -FilePath $summary -Append -Encoding utf8
    Write-Host "=== $name : $status, $min min" -ForegroundColor $(if ($code -eq 0) { "Green" } else { "Red" })
}

if ($Phase -eq "A") {
    Step "selftest" @("test_m2.py")
    if ($script:failed -contains "selftest") { Write-Host "Self-test failed: stopping. See logs\selftest.log." -ForegroundColor Red; exit 1 }
    Step "REF" @("ablate.py", "--study", "REF")
    foreach ($s in "D8", "D9", "D10", "D11", "D12", "D13", "D14", "D15", "D16", "D17", "D18", "D21q", "D23",
                   "D7", "D1", "D2", "D3", "D4", "D5", "A2", "A3") {
        Step $s @("ablate.py", "--study", $s)
    }
    Step "G1G2" @("generalize.py", "--test", "both")
    Step "D6" @("oracle_study.py")
    Step "S1S2" @("theory_stats.py")
    Step "D20" @("d20_cue_resolution.py")
    Step "D20F" @("d20_cue_resolution.py", "--final")
    Step "R6" @("r6_review.py")
    Step "tables" @("paper_tables.py")
} elseif ($Phase -eq "C") {
    if (-not (Test-Path -LiteralPath (Join-Path $repo "results\TEST\TEST.md"))) {
        throw "Phase C comes after Phase B (results\TEST\TEST.md not found)."
    }
    $W = "models\final_np.npz"
    $L = "models\lite_np.npz"
    Step "selftestC" @("test_m2.py")
    if ($script:failed -contains "selftestC") { Write-Host "Self-test failed: stopping. See logs\selftestC.log." -ForegroundColor Red; exit 1 }
    Step "EQUIV" @("equivalence.py")
    Step "EQUIVLU" @("equivalence.py", "--lu")                  # Lu RT through the same fast code
    Step "EXTERNAL" @("external_methods.py", "--export")
    $eq = Join-Path $repo "results\EQUIV\table.md"
    $fast = (Test-Path -LiteralPath $eq) -and ((Get-Content -LiteralPath $eq -Raw) -match "\*\*PASSED\*\*")
    $ours = if ($fast) { "ours,ours_fast,ours_lite,ours_lite_fast" } else { "ours,ours_lite" }
    if (-not $fast) { Write-Host "The fast path has not passed EQUIV: it is left out of the timing." -ForegroundColor Yellow }
    $img = @("bench_pipeline.py", "--images", "data\Color250_rgb", "--model", $W, "--model-lite", $L, "--threads", "1")
    if ($script:only.Count -eq 0 -or $script:only -contains "timingC_1t") { Write-Host "One minute of rest before the timing: please leave the PC alone."; Start-Sleep -Seconds 60 }
    Step "timingC_1t" ($img + @("--label", "pc-C", "--methods", "bt709,cv2decolor,lu_rt,lu_rt_brief,lu_rt_brief_fast,gpep_copd,$ours"))
    Step "timingC_sizes" ($img + @("--label", "pc-C-sizes", "--sizes", "256", "512", "1024", "--n", "50", "--methods", "bt709,cv2decolor,lu_rt_brief,lu_rt_brief_fast,gpep_copd,$ours"))
    Step "timingC_dcn_cpu" ($img + @("--label", "pc-C-dcn", "--sizes", "256", "512", "1024", "--n", "10", "--warmup", "2", "--no-stages", "--methods", "dcn_a"))
    Step "timingC_dcn_gpu" @("external_methods.py", "--time-gpu")
    Write-Host "`n*** QUIET PART DONE: light use of the PC is fine from here ***`n" -ForegroundColor Green
    Step "TESTC" @("evaluate_test.py", "--nr")
    Step "QUAL" @("qualitative.py")
    Step "TESTDIAG" @("test_diagnostics.py", "--nr")            # clipped pixels, cap of 10 %, shared photos
    Step "G1F" @("generalize.py", "--test", "G1", "--final")    # leave-one-source-out for the frozen method
    Step "SCENECLIP" @("make_scene_clip.py")
    Step "D19S" @("video_runtime.py", "--study", "D19S", "--clip", $Clip)
    Step "DOWNSTATS" @("downstream.py")                         # reads the finished runs back; new statistics only
    Step "tables1" @("paper_tables.py")
    Step "FLOWERS" @("downstream_posthoc.py", "--datasets", "Flowers102")
    Step "FEW" @("downstream_posthoc.py", "--datasets", "UCM", "AID", "--few", "10")
    Step "UCM_ARMS" @("downstream_posthoc.py", "--datasets", "UCM")
    Step "AID_ARMS" @("downstream_posthoc.py", "--datasets", "AID")
    Step "tables" @("paper_tables.py")
} else {
    if (-not (Test-Path -LiteralPath (Join-Path $repo "models\manifest.json"))) {
        throw "No frozen model: run freeze.py first (Phase B scores the test sets once, after freezing)."
    }
    $W = "models\final_np.npz"
    Step "TEST" @("evaluate_test.py", "--nr")
    Step "E4" @("e4_human.py", "--nr")
    Step "G2frozen" @("generalize.py", "--test", "G2", "--frozen")
    Step "D19" @("video_runtime.py", "--study", "D19", "--clip", $Clip)
    Step "D22" @("video_runtime.py", "--study", "D22")          # writes "not applicable" for the energy method
    Step "S7" @("video_runtime.py", "--study", "S7")
    Step "DOWNSTREAM" @("downstream.py")
    $L = "models\lite_np.npz"
    $bench = @("bench_pipeline.py", "--images", "data\Color250_rgb", "--model", $W, "--model-lite", $L,
               "--methods", "bt709,bt709stretch,cv2decolor,lu_rt,lu_rt_brief,ours,ours_lite,ours_f32")
    Step "timing_1t" ($bench + @("--threads", "1"))
    Step "timing_0t" ($bench + @("--threads", "0"))
    Step "timing_sizes" @("bench_pipeline.py", "--images", "data\Color250_rgb", "--model", $W, "--model-lite", $L,
                          "--threads", "1", "--label", "pc-sizes", "--sizes", "256", "512", "1024", "--n", "50",
                          "--no-stages", "--methods", "bt709,cv2decolor,lu_rt,lu_rt_brief,ours,ours_lite")
    Step "tables" @("paper_tables.py")
}
Write-Host "`nPhase $Phase finished. Summary: logs\RUN_SUMMARY.md" -ForegroundColor Cyan
if ($script:failed.Count) { Write-Host "Failed steps: $($script:failed -join ', ') (their logs are in logs\)" -ForegroundColor Red }
