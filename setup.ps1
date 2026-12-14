# Complete Antigravity Video Editing Tool Kit - Windows launcher (runs setup.sh inside WSL2 Ubuntu)
# Usage (PowerShell):  Set-ExecutionPolicy -Scope Process Bypass; .\setup.ps1 [-- setup.sh options, e.g. --all]
$ErrorActionPreference = "Stop"
$kit = Split-Path -Parent $MyInvocation.MyCommand.Path

function Test-Wsl {
  try { $null = & wsl.exe -l -q 2>$null; return ($LASTEXITCODE -eq 0) } catch { return $false }
}

if (-not (Test-Wsl)) {
  Write-Host "[avt] WSL2 not found. Installing WSL2 + Ubuntu (needs admin, then a reboot)..." -ForegroundColor Yellow
  Start-Process -Verb RunAs -FilePath "wsl.exe" -ArgumentList "--install -d Ubuntu" -Wait
  Write-Host "[avt] Reboot, open Ubuntu once to create your Linux user, then run .\setup.ps1 again." -ForegroundColor Yellow
  exit 0
}

$distros = (& wsl.exe -l -q) -replace "\0", "" | Where-Object { $_ -match "\S" }
if (-not ($distros -match "Ubuntu")) {
  Write-Host "[avt] Installing Ubuntu for WSL..." -ForegroundColor Yellow
  & wsl.exe --install -d Ubuntu
  Write-Host "[avt] Open Ubuntu once to create your user, then run .\setup.ps1 again."
  exit 0
}

$wslPath = (& wsl.exe -d Ubuntu wslpath -a ($kit -replace "\\", "/")).Trim()
Write-Host "[avt] running setup.sh inside WSL at $wslPath" -ForegroundColor Cyan
$extra = $args -join " "
& wsl.exe -d Ubuntu bash -lc "cd '$wslPath' && chmod +x setup.sh scripts/*.sh && ./setup.sh $extra"
exit $LASTEXITCODE
