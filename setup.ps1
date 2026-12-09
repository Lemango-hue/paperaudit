# One-command setup for Windows (PowerShell):
#     powershell -ExecutionPolicy Bypass -File setup.ps1
# Creates .venv, installs requirements.txt, runs the self-test. Safe to run again.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Find-Python {
    foreach ($c in @(@("py", "-3.12"), @("py", "-3"), @("python"), @("python3"))) {
        $exe = $c[0]; $pre = @($c | Select-Object -Skip 1)
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        try { $v = & $exe @pre -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null } catch { continue }
        if ($LASTEXITCODE -eq 0 -and $v -match '^3\.(\d+)$' -and [int]$Matches[1] -ge 10) { $r = @($exe) + $pre; return , $r }
    }
    return $null
}

Write-Host "[1/3] Python" -ForegroundColor Cyan
$py = Find-Python
if (-not $py) {
    Write-Host "Python 3.10 or newer was not found. Install Python 3.12 from https://www.python.org/downloads/ (tick 'Add python.exe to PATH') and run this again." -ForegroundColor Red
    exit 1
}
$exe = $py[0]; $pre = @($py | Select-Object -Skip 1)
$ver = & $exe @pre -c "import sys; print(sys.version.split()[0])"
Write-Host "      using Python $ver ($($py -join ' '))"
if ($ver -notmatch '^3\.12\.') { Write-Host "      note: results were measured with Python 3.12" -ForegroundColor Yellow }

Write-Host "[2/3] Installing into .venv (about a minute)" -ForegroundColor Cyan
if (-not (Test-Path ".venv\Scripts\python.exe")) { & $exe @pre -m venv .venv }
$vpy = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$ErrorActionPreference = "Continue"
& $vpy -m pip install --disable-pip-version-check -q --upgrade pip 2>&1 | Out-Null
& $vpy -m pip install --disable-pip-version-check -q -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Host "pip could not install requirements.txt (see the message above)." -ForegroundColor Red; exit 1 }

Write-Host "[3/3] Self-test" -ForegroundColor Cyan
& $vpy review.py --selftest
if ($LASTEXITCODE -ne 0) { Write-Host "The self-test failed (see above)." -ForegroundColor Red; exit 1 }

$key = if ($env:ANTHROPIC_API_KEY) { "set: reviews will use Claude" } else { "not set: reviews will use rules only (set it to use Claude)" }
Write-Host ""
Write-Host "Ready. ANTHROPIC_API_KEY is $key." -ForegroundColor Green
Write-Host "Review a collection (one folder per paper):"
Write-Host "    .venv\Scripts\python review.py <collection_dir> --out out/"
Write-Host "Check every citation of the result:"
Write-Host "    .venv\Scripts\python verify_citations.py out/ <collection_dir>"
