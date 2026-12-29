## What problem does BLACKBOX solve?

When a PC slows down or an app crashes, the evidence can disappear before you open Task Manager. Start BLACKBOX beforehand to compare readings, inspect Windows events and replay the recorded timeline.

## Windows x64

Use Windows 10/11 with Microsoft Edge WebView2 Runtime. Choose **BLACKBOX-Setup-x64.exe** for per-user installation or extract **BLACKBOX-Portable-x64.zip** and keep its folders together. Both start paused. Login launch is optional in Setup. The tray offers manual and opt-in startup checks through GitHub. Review and install updates yourself.

These files have signed GitHub build provenance. They lack a Windows Authenticode publisher signature. Windows may display an unknown publisher warning. Verify provenance with GitHub CLI before installation.

```powershell
gh attestation verify BLACKBOX-Setup-x64.exe --repo pritammedhi/BLACKBOX
Get-FileHash BLACKBOX-Setup-x64.exe -Algorithm SHA256
```

Compare the hash with SHA256SUMS.txt. The local history contains application names and remains after uninstall. Clear it from Storage & privacy before uninstalling if needed. Spikes cannot establish causation.
