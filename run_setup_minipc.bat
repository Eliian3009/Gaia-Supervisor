@echo off
REM Lance le setup reseau Mini-PC en admin (1 seul clic UAC) et affiche le resume.
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process powershell.exe -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File \"C:\Users\sangoku\Gaia-Supervisor\_apply_all_final.ps1\"' -Verb RunAs -Wait"
echo.
echo ===================================================
echo  RESUME DU SETUP
echo ===================================================
type "C:\Users\sangoku\Gaia-Supervisor\_apply_all_final.log" 2>nul | more
echo ===================================================
echo  Verifie le partage: Get-SmbShare -Name Gaia
echo ===================================================
pause
