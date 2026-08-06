@echo off
chcp 65001 >nul
cd /d "%~dp0"
call scripts\Build-Presentation-Ergonomie.bat
