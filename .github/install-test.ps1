$ErrorActionPreference = "Stop"
$compiler = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
if (!(Test-Path $compiler)) {
    choco install innosetup --yes --no-progress
}
& $compiler installer.iss
if ($LASTEXITCODE) { throw "Installer compilation failed" }
$dir = Join-Path $env:RUNNER_TEMP 'P14-test'
$link = Join-Path ([Environment]::GetFolderPath('Startup')) 'P14 BLACKBOX.lnk'
function Install-App($tasks) {
    $p = Start-Process -FilePath '.\out\BLACKBOX-Setup-x64.exe' -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=`"$dir`" /TASKS=`"$tasks`"" -PassThru -Wait
    if ($p.ExitCode) { throw "Install failed" }
}
Install-App ''
if (Test-Path $link) { throw "Startup enabled by default" }
& ./.github/smoke.ps1 -Executable "$dir\BLACKBOX.exe"
Install-App 'startup'
if (!(Test-Path $link)) { throw "Missing requested startup shortcut" }
$p = Start-Process -FilePath "$dir\unins000.exe" -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -PassThru -Wait
if ($p.ExitCode -or (Test-Path $link) -or (Test-Path "$dir\BLACKBOX.exe")) { throw "Uninstall failed" }
Compress-Archive -Path dist\BLACKBOX -DestinationPath out\BLACKBOX-Portable-x64.zip
Get-ChildItem out -File | Get-FileHash -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $(Split-Path $_.Path -Leaf)" } | Set-Content out\SHA256SUMS.txt -Encoding ascii
