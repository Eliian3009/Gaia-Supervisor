@echo off
REM run_ci.ps1 — Wrapper cmd pour CI unifié (V67)
REM PowerShell 5.1 natif (appele depuis batch) — ne requiert pas pwsh7.
REM Lance ci_unified.sh via bash git-bash, propage CI_EXIT.
REM Usage : call scripts\ci\run_ci.bat  &&  echo %CI_EXIT%
setlocal enabledelayedexpansion

set "BASH_EXE=C:\Program Files\Git\bin\bash.exe"
if not exist "%BASH_EXE%" set "BASH_EXE=C:\Program Files\Git\git-bash.exe"

REM --check validé (PyInstaller 6.x : pas de --dry-run) → CI safe
"%BASH_EXE%" -c "bash $(cd /d "%~dp0" && pwd)/ci_unified.sh"
set "CI_EXIT=%ERRORLEVEL%"
endlocal & set "CI_EXIT=%CI_EXIT%"
exit /b %CI_EXIT%
