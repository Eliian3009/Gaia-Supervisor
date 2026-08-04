; Inno Setup — Gaia-Opal MSI (sources lisibles à côté de l'exe)
; Compiler : iscc installer\gaia_opal.iss

#define MyAppName "Gaia-Opal"
#define MyAppVersion "1.1.1"
#define MyAppPublisher "Gaia"
#define MyAppExeName "Gaia-Opal.exe"

[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\Gaia-Opal
DefaultGroupName=Gaia-Opal
OutputDir=..\dist\installer
OutputBaseFilename=Gaia-Opal-Setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer une icône sur le Bureau"; GroupDescription: "Raccourcis:"
Name: "startup"; Description: "Lancer au démarrage Windows"; GroupDescription: "Raccourcis:"; Flags: unchecked

[Files]
; Build PyInstaller one-folder avant : pyinstaller build_opal.spec
Source: "..\dist\Gaia-Opal\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Gaia-Opal\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; Code sources lisibles (sans .git, venv, dist)
Source: "..\modules\*"; DestDir: "{app}\GaiaOpal-Sources\modules"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\ui\*"; DestDir: "{app}\GaiaOpal-Sources\ui"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\apps\*"; DestDir: "{app}\GaiaOpal-Sources\apps"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\core\*"; DestDir: "{app}\GaiaOpal-Sources\core"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\kernel\*"; DestDir: "{app}\GaiaOpal-Sources\kernel"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\gaia_opal.py"; DestDir: "{app}\GaiaOpal-Sources"; Flags: ignoreversion
Source: "..\gaia.json"; DestDir: "{app}\GaiaOpal-Sources"; Flags: ignoreversion
Source: "README-INSTALLATION.md"; DestDir: "{app}\GaiaOpal-Sources"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userstartup}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: startup

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Lancer Gaia-Opal"; Flags: nowait postinstall skipifsilent
