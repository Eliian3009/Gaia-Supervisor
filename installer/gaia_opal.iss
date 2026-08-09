; Inno Setup — Gaia-Opal / Ga-ia — installateur complet Windows
; Build : powershell -File installer\Build-Installer.ps1
; Ou    : iscc installer\gaia_opal.iss /DMyAppVersion=1.2.0-opal

#ifndef MyAppVersion
  #define MyAppVersion "1.2.0-opal"
#endif
#define MyAppName "Gaia-Opal"
#define MyAppPublisher "Gaia"
#define MyAppDistName "Gaia-Opal-{#MyAppVersion}"
#define MyAppExeName "Gaia-Opal-{#MyAppVersion}.exe"
#define MyAppURL "https://github.com/Eliian3009/Gaia-Supervisor"

[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567891}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
DefaultDirName={autopf}\Gaia-Opal
DefaultGroupName=Gaia-Opal
DisableProgramGroupPage=yes
OutputDir=..\dist\installer
OutputBaseFilename=Gaia-Opal-Setup-{#MyAppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer une icône Ga-ia sur le Bureau"; GroupDescription: "Raccourcis:"; Flags: checked
Name: "installprereqs"; Description: "Installer Ollama + FFmpeg + configurer GAIA_BASE"; GroupDescription: "Prérequis:"; Flags: checked
Name: "pullmodels"; Description: "Télécharger le modèle chat Ollama (nemotron-nano:9b)"; GroupDescription: "Prérequis:"; Flags: checked
Name: "startup"; Description: "Lancer Ga-ia au démarrage Windows"; GroupDescription: "Raccourcis:"; Flags: unchecked

[Files]
; ── Application PyInstaller (build avant : pyinstaller build_opal.spec)
Source: "..\dist\{#MyAppDistName}\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\{#MyAppDistName}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

; ── Installateur & scripts
Source: "Setup-Gaia.ps1"; DestDir: "{app}\installer"; Flags: ignoreversion
Source: "Install-Gaia.bat"; DestDir: "{app}\installer"; Flags: ignoreversion
Source: "prerequisites.json"; DestDir: "{app}\installer"; Flags: ignoreversion
Source: "config\gaia.json.template"; DestDir: "{app}\installer\config"; Flags: ignoreversion
Source: "README-INSTALLATION.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\Ensure-Ollama.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\Lancer-GaiaOpal.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\Lancer-GaiaOpal-Mode-Simple.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\Lancer-GaiaOpal-Mode-Expert.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\Lancer-GaiaOpal-Avec-Ollama.bat"; DestDir: "{app}"; Flags: ignoreversion

; ── Sources lisibles (optionnel — debug / audit)
Source: "..\modules\*"; DestDir: "{app}\GaiaOpal-Sources\modules"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\ui\*"; DestDir: "{app}\GaiaOpal-Sources\ui"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\apps\*"; DestDir: "{app}\GaiaOpal-Sources\apps"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\core\*"; DestDir: "{app}\GaiaOpal-Sources\core"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\kernel\*"; DestDir: "{app}\GaiaOpal-Sources\kernel"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "__pycache__\*"
Source: "..\gaia_opal.py"; DestDir: "{app}\GaiaOpal-Sources"; Flags: ignoreversion
Source: "..\gaia.json"; DestDir: "{app}\GaiaOpal-Sources"; Flags: ignoreversion
Source: "..\VERSION"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Ga-ia (mode simple)"; Filename: "{app}\Lancer-GaiaOpal-Mode-Simple.bat"; WorkingDir: "{app}"
Name: "{group}\Ga-ia (mode expert)"; Filename: "{app}\Lancer-GaiaOpal-Mode-Expert.bat"; WorkingDir: "{app}"
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Configurer les prérequis"; Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\installer\Setup-Gaia.ps1"" -Mode PostInstall"; WorkingDir: "{app}"
Name: "{autodesktop}\Ga-ia"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userstartup}\Ga-ia"; Filename: "{app}\{#MyAppExeName}"; Tasks: startup

[Registry]
Root: HKCU; Subkey: "Environment"; ValueType: string; ValueName: "GAIA_BASE"; ValueData: "{userdocs}\Gaia"; Flags: uninsdeletevalue

[Run]
; Post-install : Ollama, FFmpeg, GAIA_BASE, modèles
Filename: "powershell.exe"; \
  Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\installer\Setup-Gaia.ps1"" -Mode PostInstall -RepoRoot ""{app}"" -GaiaBase ""{userdocs}\Gaia"" -SkipPython"; \
  StatusMsg: "Installation des prérequis (Ollama, FFmpeg, configuration)…"; \
  Flags: waituntilterminated; Tasks: installprereqs

Filename: "powershell.exe"; \
  Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Ensure-Ollama.ps1"" -Warm -PullIfMissing -Quiet"; \
  StatusMsg: "Téléchargement du modèle Ollama…"; \
  Flags: waituntilterminated; Tasks: pullmodels

Filename: "{app}\{#MyAppExeName}"; Description: "Lancer Ga-ia maintenant"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{userdocs}\Gaia\logs\install-*"

[Code]
function InitializeSetup(): Boolean;
begin
  if not FileExists(ExpandConstant('..\dist\{#MyAppDistName}\{#MyAppExeName}')) then
  begin
    MsgBox('{#MyAppExeName} introuvable.' + #13#10 +
      'Lance d''abord : pyinstaller build_opal.spec --noconfirm --clean' + #13#10 +
      'Ou : powershell -File installer\Build-Installer.ps1',
      mbError, MB_OK);
    Result := False;
  end
  else
    Result := True;
end;
