$script:SpermieCursorKeys = @(
    "Arrow",
    "Hand",
    "Wait",
    "AppStarting",
    "IBeam",
    "No",
    "Help",
    "Crosshair",
    "SizeNS",
    "SizeWE",
    "SizeNWSE",
    "SizeNESW",
    "SizeAll"
)

function Set-WindowsCursorsAndSize {
    param(
        [hashtable]$CursorMap,
        [int]$CursorSize
    )

    $regPath = "HKCU:\Control Panel\Cursors"
    foreach ($key in $script:SpermieCursorKeys) {
        $val = ""
        if ($CursorMap.ContainsKey($key) -and $null -ne $CursorMap[$key]) {
            $val = [string]$CursorMap[$key]
        }
        Set-ItemProperty -Path $regPath -Name $key -Value $val
    }
    Set-ItemProperty -Path $regPath -Name "CursorBaseSize" -Value $CursorSize -Type DWord

    if (-not ("SpermieWin32Cursor" -as [type])) {
        Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public static class SpermieWin32Cursor {
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, IntPtr pvParam, uint fWinIni);
}
"@
    }

    $SPI_SETCURSORS = 0x0057
    $SPI_SETCURSORSIZE = 0x2029
    $SPIF_UPDATEINIFILE = 0x01
    $SPIF_SENDCHANGE = 0x02

    $okSize = [SpermieWin32Cursor]::SystemParametersInfo(
        $SPI_SETCURSORSIZE, 0, [IntPtr]$CursorSize, $SPIF_UPDATEINIFILE -bor $SPIF_SENDCHANGE
    )
    if (-not $okSize) {
        throw "Gagal mengatur ukuran cursor ($CursorSize px) via SystemParametersInfo."
    }

    $ok = [SpermieWin32Cursor]::SystemParametersInfo(
        $SPI_SETCURSORS, 0, [IntPtr]::Zero, $SPIF_SENDCHANGE
    )
    if (-not $ok) {
        throw "Gagal memanggil SystemParametersInfo untuk refresh cursor."
    }
}

function Stop-SpermieClickFX {
    $procs = @(Get-Process -Name "ClickFX" -ErrorAction SilentlyContinue)
    if ($procs.Count -eq 0) {
        return $false
    }

    # Kirim sinyal graceful exit supaya tray icon bersih tanpa ghost icon
    try {
        $ev = [System.Threading.EventWaitHandle]::OpenExisting("Local\SpermieClickFX_Stop")
        try {
            $null = $ev.Set()
        } finally {
            $ev.Dispose()
        }
    } catch {
        # Abaikan jika event tidak ditemukan
    }

    foreach ($p in $procs) {
        if (-not $p.WaitForExit(1500)) {
            try {
                Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
                $null = $p.WaitForExit(1500)
            } catch {
                # Proses sudah berhenti
            }
        }
    }

    return $true
}
