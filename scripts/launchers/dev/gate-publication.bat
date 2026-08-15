@echo off
chcp 65001 >nul
REM Gate publication v1.0_Final (DEBUG-FULL.md)
set "HERE=%~dp0..\.."
call "%HERE%\scripts\launchers\_common.bat" || (pause & exit /b 1)
set "QT_QPA_PLATFORM=offscreen"
set "GAIA_SIM=1"
cd /d "%HERE%"

echo ═══ Gaia-Opal — Gate publication ═══
set "FAIL=0"

echo [1/4] Registry...
"%PY%" tools\export_registry.py --check || set "FAIL=1"
echo.

echo [2/4] 5 skins...
"%PY%" scripts\verify_skin_button_logic.py || set "FAIL=1"
echo.

echo [3/4] Boutons UI...
"%PY%" ui_audit.py || set "FAIL=1"
echo.

echo [4/4] Pytest gate...
"%PY%" -m pytest tests\test_skin_button_logic.py tests\test_ui_skin.py tests\test_apps_action_matrix.py tests\test_modules_validation.py tests\test_expert_shell.py tests\gui\test_smoke_ui.py tests\test_version.py tests\test_boot_chain.py tests\test_knowledge_ui.py -q --tb=line || set "FAIL=1"
echo.

if "%FAIL%"=="0" (echo [OK] Gate publication PASS) else (echo [ECHEC] Gate publication)
pause
exit /b %FAIL%
