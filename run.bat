@echo off
echo ============================================================
echo Selenium to Playwright Converter - Startup
echo ============================================================

echo.
echo Step 1: Installing Python 3 from Microsoft Store...
echo.
powershell -Command "Start-Process ms-windows-store: -ArgumentList 'ms-app://windows.store/review?productId=9NRWMJP3717K'"

timeout /t 10
echo.
echo Step 2: Once Python is installed, press any key to continue...
pause

cd /d "%~dp0"
echo.
echo Step 3: Starting Converter UI on http://localhost:5000...
echo.

python app_standalone.py

pause
