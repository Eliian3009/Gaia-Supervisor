@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python scripts\build_interfaces_html.py
if errorlevel 1 pause
exit /b %ERRORLEVEL%
