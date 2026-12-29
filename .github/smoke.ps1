param([string]$Executable = ".\dist\BLACKBOX\BLACKBOX.exe")
$ErrorActionPreference = "Stop"
$app = Start-Process -FilePath $Executable -PassThru
try {
    for ($i=0; $i -lt 60; $i++) {
        Start-Sleep -Milliseconds 500
        $app.Refresh()
        if ($app.HasExited) { throw "App exited before window appeared" }
        if ($app.MainWindowTitle -eq "P14 BLACKBOX") {
            Start-Sleep -Seconds 3
            $app.Refresh()
            if (-not $app.Responding -or $app.HasExited) { throw "Window unresponsive" }
            Write-Output "Packaged window appeared and responded"
            if (-not $app.CloseMainWindow() -or -not $app.WaitForExit(15000)) { throw "Close failed" }
            if ($app.ExitCode -ne 0) { throw "Unexpected exit code" }
            return
        }
    }
    throw "Timed out waiting for the packaged window"
} finally {
    if (-not $app.HasExited) { $app.Kill() }
}
