[Setup]
AppId=RA-Celular-Tool
AppName=RA Celular Tool
AppVersion=6.0.0-rc1
DefaultDirName={localappdata}\Programs\RA Celular Tool
DefaultGroupName=RA Celular Tool
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputDir=installer-output
OutputBaseFilename=RA-Celular-Setup
Compression=lzma2
SolidCompression=yes
[Files]
Source: "dist\RA Celular\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\RA Celular Tool"; Filename: "{app}\RA Celular.exe"
[Run]
Filename: "{app}\RA Celular.exe"; Description: "Abrir RA Celular Tool"; Flags: nowait postinstall skipifsilent
