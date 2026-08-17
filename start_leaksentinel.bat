@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel%==0 (
    python -c "import PySide6, requests" >nul 2>nul
    if %errorlevel%==0 (
        python "%~dp0leaksentinel_qt.py"
        set RC=%errorlevel%
        if not "%RC%"=="0" (
            echo.
            echo LeakSentinel exited with code %RC%.
            echo Check leaksentinel_crash.log if it exists.
            pause
        )
        exit /b %RC%
    )
)

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 -c "import PySide6, requests" >nul 2>nul
    if %errorlevel%==0 (
        py -3 "%~dp0leaksentinel_qt.py"
        set RC=%errorlevel%
        if not "%RC%"=="0" (
            echo.
            echo LeakSentinel exited with code %RC%.
            pause
        )
        exit /b %RC%
    )
)

echo No usable Python environment with PySide6 and requests.
echo Run: python -m pip install -r requirements.txt
pause
exit /b 1
