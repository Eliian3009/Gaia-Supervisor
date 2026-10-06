[Setup]
AppName=Gaia-Opal
AppVersion=1.0_Final
DefaultDirName={autopf}\Gaia-Opal
DefaultGroupName=Gaia-Opal
OutputDir=dist\installer
OutputBaseFilename=Gaia-Opal-Setup-1.0_Final
Compression=lzma2/ultra64
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64

[Files]
Source: "dist\Gaia-Opal-1.0_Final\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autodesktop}\Gaia-Opal"; Filename: "{app}\Gaia-Opal-1.0_Final.exe"
Name: "{group}\Gaia-Opal"; Filename: "{app}\Gaia-Opal-1.0_Final.exe"
