@echo off
chcp 65001 >nul
set "HERE=%~dp0..\..\.."
cd /d "%HERE%"
call scripts\Build-Presentation-Ergonomie.bat
