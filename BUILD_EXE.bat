@echo off
setlocal
cd /d "%~dp0"

set "BUILD_PY=%~dp0.build-venv\Scripts\python.exe"
if not exist "%BUILD_PY%" (
    echo Preparing isolated build environment...
    where py >nul 2>nul
    if %errorlevel%==0 (
        py -3 -m venv "%~dp0.build-venv"
    ) else (
        python -m venv "%~dp0.build-venv"
    )
)
if not exist "%BUILD_PY%" goto failed

"%BUILD_PY%" -m pip install --upgrade pip
if errorlevel 1 goto failed
"%BUILD_PY%" -m pip install -r "%~dp0requirements-build.txt"
if errorlevel 1 goto failed

"%BUILD_PY%" -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name SnowLens ^
  --icon "%~dp0assets\snowlens-icon.ico" ^
  --add-data "%~dp0assets\snowlens-icon.ico;assets" ^
  "%~dp0snowlens_qt.py"
if errorlevel 1 goto failed

echo.
echo Build complete: %~dp0dist\SnowLens.exe
pause
exit /b 0

:failed
echo.
echo SnowLens build failed.
pause
exit /b 1
