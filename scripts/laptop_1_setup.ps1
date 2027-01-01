# laptop_1_setup.ps1 -- once: makes .venv and installs what the method, the timing and the demo need (about 3 min).
#   powershell -ExecutionPolicy Bypass -File scripts\laptop_1_setup.ps1
# No PyTorch: the method runs with NumPy and OpenCV. For the experiments use  pip install -r requirements.txt  instead.
param([string]$Python = "3.14")
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
& py "-$Python" --version
if ($LASTEXITCODE -ne 0) { throw "Python $Python is not installed: install it from python.org or name another version with -Python." }
if (-not (Test-Path -LiteralPath ".venv")) { & py "-$Python" -m venv .venv }
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install numpy==2.4.4 opencv-python==5.0.0.93 pillow==12.2.0 psutil==7.2.2
if ($LASTEXITCODE -ne 0) { throw "pip failed: see the lines above." }
& $py src\device.py
& $py src\pi_decolor.py --self-test --weights models\final_np.npz
Write-Host "Setup done. Next: laptop_2_check_bench.ps1" -ForegroundColor Green
