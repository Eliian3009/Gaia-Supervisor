@echo off
REM Force la creation du partage Gaia en contexte admin eleve (via runas)
net share Gaia=C:\Gaia /GRANT:S-1-1-0,READ 2>&1
echo ---SHARE_CREATE_RESULT=$?---
icacls "C:\Gaia" /grant "*S-1-1-0:(OI)(CI)F" 2>&1
echo ---ICACLS_RESULT=$?---
net share 2>&1
pause
