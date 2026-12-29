#define Ver "1.0.0"
[Setup]
AppId=P14.BLACKBOX
AppName=P14 BLACKBOX
AppVersion={#Ver}
AppPublisher=P14
AppPublisherURL=https://github.com/pritammedhi/BLACKBOX
DefaultDirName={localappdata}\Programs\P14 BLACKBOX
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=out
OutputBaseFilename=BLACKBOX-Setup-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\BLACKBOX.exe
[Tasks]
Name: "startup"; Description: "Open BLACKBOX at sign-in (recording starts paused)"; Flags: unchecked
[Files]
Source: "dist\BLACKBOX\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
[Icons]
Name: "{userprograms}\P14 BLACKBOX"; Filename: "{app}\BLACKBOX.exe"
Name: "{userstartup}\P14 BLACKBOX"; Filename: "{app}\BLACKBOX.exe"; Tasks: startup
[InstallDelete]
Type: files; Name: "{userstartup}\P14 BLACKBOX.lnk"
[Run]
Filename: "{app}\BLACKBOX.exe"; Description: "Open BLACKBOX"; Flags: postinstall nowait skipifsilent
