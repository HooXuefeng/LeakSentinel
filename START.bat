@echo off
setlocal
cd /d "%~dp0"

set "VENV_PY=%~dp0.venv\Scripts\python.exe"
if exist "%VENV_PY%" goto run

echo Preparing SnowLens local environment...
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 -m venv "%~dp0.venv"
) else (
    python -m venv "%~dp0.venv"
)
if not exist "%VENV_PY%" goto failed

"%VENV_PY%" -m pip install --upgrade pip
if errorlevel 1 goto failed
"%VENV_PY%" -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 goto failed

:run
start "" "%VENV_PY%" "%~dp0snowlens_qt.py"
exit /b 0

:failed
echo.
echo SnowLens setup failed. Check the network connection and Python installation.
pause
exit /b 1
