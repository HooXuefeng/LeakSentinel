@echo off
setlocal
cd /d "%~dp0"
set "PYINSTALLER_CONFIG_DIR=%~dp0.build-cache"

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

"%BUILD_PY%" -m PyInstaller --noconfirm --clean "%~dp0SnowLens.spec"
if errorlevel 1 goto failed

echo Verifying packaged application startup...
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$p=Start-Process -FilePath '%~dp0dist\SnowLens.exe' -PassThru -WindowStyle Hidden; Start-Sleep -Seconds 8; if ($p.HasExited) { exit 1 }; Stop-Process -Id $p.Id"
if errorlevel 1 goto failed

echo.
echo Build complete: %~dp0dist\SnowLens.exe
if /I not "%~1"=="/nopause" pause
exit /b 0

:failed
echo.
echo SnowLens build failed.
if /I not "%~1"=="/nopause" pause
exit /b 1
