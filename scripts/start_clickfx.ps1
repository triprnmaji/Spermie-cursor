param(
    [ValidateSet("auto", "white", "cyan")]
    [string]$Theme = "auto"
)

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $scriptDir "common.ps1")

$csPath = Join-Path $scriptDir "ClickFX.cs"
$exePath = Join-Path $scriptDir "ClickFX.exe"

if (-not (Test-Path $csPath)) {
    throw "Source ClickFX.cs tidak ditemukan: $csPath"
}

$needBuild = (-not (Test-Path $exePath)) -or ((Get-Item $csPath).LastWriteTimeUtc -gt (Get-Item $exePath).LastWriteTimeUtc)

# Hentikan instance lama secara graceful sebelum rebuild / restart
$null = Stop-SpermieClickFX

if ($needBuild) {
    $csc = Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    if (-not (Test-Path $csc)) {
        $csc = Join-Path $env:WINDIR "Microsoft.NET\Framework\v4.0.30319\csc.exe"
    }
    if (-not (Test-Path $csc)) {
        throw "Compiler C# (.NET Framework csc.exe) tidak ditemukan di Windows."
    }

    Write-Host "Mengompilasi ClickFX.exe..."
    & $csc /nologo /target:winexe /optimize+ /r:System.Windows.Forms.dll /r:System.Drawing.dll "/out:$exePath" "$csPath"
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $exePath)) {
        throw "Gagal mengompilasi ClickFX.exe."
    }
}

$argsList = @()
if ($Theme -ne "auto") {
    $argsList += @("--theme", $Theme)
}

if ($argsList.Count -gt 0) {
    Start-Process -FilePath $exePath -ArgumentList $argsList
} else {
    Start-Process -FilePath $exePath
}

Write-Host "Spermie ClickFX aktif di System Tray! (Klik kanan ikon tray untuk pause/ganti tema/test/keluar)"
