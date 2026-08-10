@echo off
REM _sbm.bat - SBM = "Sauvez-Moi" : tente elevation + lance setup + log
REM Usage: double-click ou cmd admin
echo ==== Demarrage setup reseau Mini-PC (elevation UAC) ====
echo.
echo [1/2] Tentative elevation PowerShell...
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command ^
    "$u = [Security.Principal.WindowsIdentity]::GetCurrent(); ^
     $p = New-Object Security.Principal.WindowsPrincipal($u); ^
     if (-not $p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { ^
         Write-Host 'UAC_NEEDED: relance en tant qu administrateur' -ForegroundColor Yellow; ^
         exit 99 ^
     } else { ^
         Write-Host 'ADMIN_OK: elevation reussie' -ForegroundColor Green; ^
         exit 0 ^
     }"
if %ERRORLEVEL% EQU 99 (
    echo.
    echo [2/2] Elevation necessaire -- relance elevation...
    timeout /t 2 >NUL
    powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process powershell.exe -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File \"C:\Users\sangoku\Gaia-Supervisor\_apply_all_final.ps1\"' -Verb RunAs -Wait"
    echo.
) else (
    echo.
    echo [2/2] Elevation OK ou pas admin -- lance setup en direct...
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\Users\sangoku\Gaia-Supervisor\_apply_all_final.ps1"
)
echo.
echo ==== FIN SBM ====
echo.
echo === SHARE STATUS ===
powershell.exe -NoProfile -Command "Get-SmbShare | Where-Object { `$_.Name -eq 'Gaia' } | Format-Table Name,Path -AutoSize | Out-String -Width 120"
echo.
echo === LOG ===
type "C:\Users\sangoku\Gaia-Supervisor\_apply_all_final.log" 2>nul | more
pause
