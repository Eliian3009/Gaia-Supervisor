@echo off
REM Lancer Gaia-Supervisor (web locale, offline) sans console noire
powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command "cd '%~dp0'; python supervisor.py"
