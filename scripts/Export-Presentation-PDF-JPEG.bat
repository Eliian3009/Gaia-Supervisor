@echo off
chcp 65001 >nul
cd /d "%~dp0.."
set "VENV_PY=%~dp0..\.venv\Scripts\python.exe"
if exist "D:\Gaia\.venv\Scripts\python.exe" set "VENV_PY=D:\Gaia\.venv\Scripts\python.exe"
if exist "%VENV_PY%" (
    "%VENV_PY%" "%~dp0export_presentation.py"
) else (
    python "%~dp0export_presentation.py"
)
if errorlevel 1 pause
exit /b %ERRORLEVEL%
