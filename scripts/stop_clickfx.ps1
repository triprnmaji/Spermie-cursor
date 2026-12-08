$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptDir "common.ps1")

if (Stop-SpermieClickFX) {
    Write-Host "ClickFX berhasil dimatikan."
} else {
    Write-Host "ClickFX sedang tidak berjalan."
}
