param(
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptDir "common.ps1")

$backupPath = Join-Path $scriptDir "backup_cursors.json"
$restoreMap = @{}
$restoreSize = 32

if (Test-Path $backupPath) {
    $backup = Get-Content -Path $backupPath -Raw | ConvertFrom-Json
    foreach ($key in $script:SpermieCursorKeys) {
        if ($null -ne $backup.PSObject.Properties[$key] -and $null -ne $backup.$key) {
            $restoreMap[$key] = [string]$backup.$key
        } else {
            $restoreMap[$key] = ""
        }
    }
    if ($null -ne $backup.PSObject.Properties["CursorBaseSize"] -and $null -ne $backup.CursorBaseSize) {
        $restoreSize = [int]$backup.CursorBaseSize
    }
} else {
    foreach ($key in $script:SpermieCursorKeys) {
        $restoreMap[$key] = ""
    }
}

if ($DryRun) {
    foreach ($key in $script:SpermieCursorKeys) {
        Write-Host "[DryRun] $key -> '$($restoreMap[$key])'"
    }
    Write-Host "[DryRun] CursorBaseSize -> $restoreSize"
    exit 0
}

Set-WindowsCursorsAndSize -CursorMap $restoreMap -CursorSize $restoreSize
$null = Stop-SpermieClickFX

Write-Host "Semua cursor ($($script:SpermieCursorKeys.Count) action + ukuran $restoreSize px) berhasil dikembalikan ke setelan awal."
