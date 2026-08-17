@echo off
setlocal
cd /d "%~dp0"

echo LeakSentinel v2 Debug
echo =====================
echo.

where python >nul 2>nul
if %errorlevel%==0 (
    python "%~dp0check_environment.py"
    if %errorlevel%==0 (
        python "%~dp0leaksentinel_qt.py"
        echo.
        echo Exit code: %errorlevel%
        pause
        exit /b
    )
)

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "%~dp0check_environment.py"
    if %errorlevel%==0 (
        py -3 "%~dp0leaksentinel_qt.py"
        echo.
        echo Exit code: %errorlevel%
        pause
        exit /b
    )
)

pause
