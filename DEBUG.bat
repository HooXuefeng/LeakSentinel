@echo off
setlocal
cd /d "%~dp0"

set "VENV_PY=%~dp0.venv\Scripts\python.exe"
if not exist "%VENV_PY%" (
    echo Run START.bat once to prepare the local environment.
    pause
    exit /b 1
)

"%VENV_PY%" "%~dp0check_environment.py"
if errorlevel 1 goto failed
"%VENV_PY%" "%~dp0snowlens_qt.py"
echo.
echo Exit code: %errorlevel%
pause
exit /b 0

:failed
pause
exit /b 1
