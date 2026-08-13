@echo off
chcp 65001 >nul
REM Build Gaia-Opal EXE + MSI installateur
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0installer\Build-Installer.ps1" %*
