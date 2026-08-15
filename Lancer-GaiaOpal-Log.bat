@echo off
REM OBSOLETE — les logs sont dans logs/ via gaia_opal_run.py ; diagnostic : Lancer-GaiaOpal-Diag.bat
echo [Gaia] Lancer-GaiaOpal-Log.bat est obsolete.
echo Utilisez Lancer-GaiaOpal-Mode-Simple.bat ou Lancer-GaiaOpal-Diag.bat
call "%~dp0Lancer-GaiaOpal-Mode-Simple.bat"
exit /b %ERRORLEVEL%
