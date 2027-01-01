# laptop_common.ps1 -- shared by the laptop scripts; do not run it directly.
$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $Repo
$py = Join-Path $Repo ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $py)) { throw "No .venv in $Repo : run scripts\laptop_1_setup.ps1 first." }
$W = "models\final_np.npz"
$L = "models\lite_np.npz"
function Test-OnBattery {
    $b = Get-CimInstance -ClassName Win32_Battery -ErrorAction SilentlyContinue
    return [bool]($b | Where-Object { $_.BatteryStatus -eq 1 })
}
$OnBattery = Test-OnBattery
if ($OnBattery) { Write-Host "POWER: on battery" -ForegroundColor Yellow } else { Write-Host "POWER: plugged in" }
function Run { $rest = @($args | Select-Object -Skip 1); & $py (Join-Path "src" $args[0]) @rest; if ($LASTEXITCODE -ne 0) { throw "stopped: $($args[0]) ended with code $LASTEXITCODE" } }
