#define MyAppName "Gaia-Opal"
#define MyAppVersion "1.0_Final"
#define MyAppPublisher "Gaia"
#define MyAppURL "https://github.com/Eliian3009/Gaia-Supervisor"
#define MyAppExeName "Gaia-Opal-1.0_Final.exe"

[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567891}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
DefaultDirName={autopf}\Gaia-Opal
DefaultGroupName=Gaia-Opal
OutputDir=dist\installer
OutputBaseFilename=Gaia-Opal-Setup-1.0_Final
Compression=lzma2/ultra64
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
WizardStyle=modern
SetupIconFile=assets\icons\gravure\logo.ico
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le Bureau"; GroupDescription: "Raccourcis:"; Flags: checkedonce

[Files]
; Inclusion de tous les fichiers du binaire autonome compilé par PyInstaller
Source: "dist\Gaia-Opal-1.0_Final\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "gaia.json"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Désinstaller {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Lancer Gaia-Opal maintenant"; Flags: nowait postinstall skipifsilent
