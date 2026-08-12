@echo off
REM Gaia-Opal V1000 — Installeur Windows (PS5.1 wrapper)
REM Trust=0 — aucune modification système, aucun secret
setlocal EnableDelayedExpansion

set "SourceDir=%USERPROFILE%\Desktop\Gaia-Opal"
set "InstallDir=%LOCALAPPDATA%\Gaia-Opal"
set "exeName=Gaia-Opal-10.0.0-opal-gaiafinal.exe"

echo ========================================
echo Gaia-Opal V1000 — Installeur Windows
echo Trust=0 — aucune modif systeme
echo ========================================

REM ── Arguments ──
if "%~1"=="-u" goto uninstall
if "%~1"=="--uninstall" goto uninstall

REM ── Vérif source ──
if not exist "%SourceDir%\%exeName%" (
    echo [ERROR] Executuable introuvable: %SourceDir%\%exeName%
    echo Lancez d'abord: pyinstaller build_opal.spec
    pause
    exit /b 1
)

echo Source : %SourceDir%
echo Dest   : %InstallDir%

REM ── Create install dir ──
if not exist "%InstallDir%" mkdir "%InstallDir%"

REM ── Copy (70MB) ──
echo [...] Copie des fichiers (70MB)...
xcopy /E /I /Y "%SourceDir%\*" "%InstallDir%\" >nul 2>&1
if exist "%InstallDir%\%exeName%" (
    echo [OK] Fichiers installes
) else (
    echo [ERROR] Copy failed
    exit /b 1
)

REM ── Raccourci Bureau ──
echo [OK] Creation raccourci Bureau...
set "PWS=powershell -ExecutionBypass -NoProfile -Command "
set "shortcut=$s=(New-Object -ComObject WScript.Shell).CreateShortcut('%USERPROFILE%\Desktop\Gaia-Opal.lnk');^
$s.TargetPath='%InstallDir%\%exeName%';^
$s.WorkingDirectory='%InstallDir%';^
$s.IconLocation='%InstallDir%\%exeName%,0';^
$s.Save()"
%PWS%%shortcut%"

echo.
echo ========================================
echo [OK] Gaia-Opal V1000_INSTALLE
echo ========================================
echo Repertoire : %InstallDir%
echo Executable : %InstallDir%\%exeName%
echo Mesh RF45  : UDP 224.0.0.150:15050
echo Monitoring : HTTP 127.0.0.1:5500/health
echo Trust      : Trust=0
echo ========================================
pause
goto :eof

:uninstall
echo [Gaia-Opal] Desinstallation...
if exist "%InstallDir%" rmdir /S /Q "%InstallDir%" && echo [OK] %InstallDir% supprime
if exist "%USERPROFILE%\Desktop\Gaia-Opal.lnk" del "%USERPROFILE%\Desktop\Gaia-Opal.lnk" && echo [OK] Raccourci supprime
echo [OK] Desinstallation terminee.
pause