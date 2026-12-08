param(
    [ValidateSet("white", "cyan")]
    [string]$Variant = "white",
    [ValidateRange(32, 128)]
    [int]$CursorSize = 40,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$rootDir = Split-Path -Parent $scriptDir
. (Join-Path $scriptDir "common.ps1")

$themeDir = Join-Path $rootDir "assets\$Variant"
$cursorMap = @{}
foreach ($key in $script:SpermieCursorKeys) {
    $ani = Join-Path $themeDir "$key.ani"
    if (-not (Test-Path $ani)) {
        throw "File cursor tidak ditemukan: $ani"
    }
    $cursorMap[$key] = $ani
}

$regPath = "HKCU:\Control Panel\Cursors"
$backupPath = Join-Path $scriptDir "backup_cursors.json"

if ($DryRun) {
    Write-Host "[DryRun] Theme valid ($($script:SpermieCursorKeys.Count) cursor): $themeDir"
    Write-Host "[DryRun] CursorBaseSize: $CursorSize"
    exit 0
}

# Simpan backup semua cursor asli tanpa menimpa key yang sudah dibackup sebelumnya
$backup = @{}
if (Test-Path $backupPath) {
    $existing = Get-Content -Path $backupPath -Raw | ConvertFrom-Json
    foreach ($prop in $existing.PSObject.Properties) {
        $backup[$prop.Name] = $prop.Value
    }
}

$dirtyBackup = $false
foreach ($key in ($script:SpermieCursorKeys + @("CursorBaseSize"))) {
    if (-not $backup.ContainsKey($key)) {
        $backup[$key] = (Get-ItemProperty -Path $regPath -Name $key -ErrorAction SilentlyContinue).$key
        $dirtyBackup = $true
    }
}
if ($dirtyBackup) {
    $backup | ConvertTo-Json | Set-Content -Path $backupPath -Encoding UTF8
}

Set-WindowsCursorsAndSize -CursorMap $cursorMap -CursorSize $CursorSize

# Jika ClickFX sedang berjalan, restart gracefully agar temanya langsung sinkron
if (Stop-SpermieClickFX) {
    $exePath = Join-Path $scriptDir "ClickFX.exe"
    if (Test-Path $exePath) {
        Start-Process -FilePath $exePath -ArgumentList "--theme", $Variant
    }
}

Write-Host "Berhasil pasang Full Pack '$Variant' ($($script:SpermieCursorKeys.Count) action, $CursorSize px) dari: $themeDir"
