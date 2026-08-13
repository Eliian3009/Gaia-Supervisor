@echo off
chcp 65001 >nul
title Gaia - Lien auto Mini-PC (RJ45)
echo Configuration du lien RJ45 avec la machine puissance (192.168.2.38)...
echo.
REM PowerShell 5.1 integre (compatible Mini-PC sans pwsh 7)
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath 'powershell.exe' -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','%~dp0Link-MiniPC.ps1'"
if errorlevel 1 (
    echo ECHEC lancement PowerShell. Lance manuellement : Link-MiniPC.ps1 en admin.
    pause
)
