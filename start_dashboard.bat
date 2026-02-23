@echo off
echo ========================================
echo Starting Oil Spill Detection Dashboard
echo ========================================
echo.

cd /d "%~dp0"

echo Starting web server...
echo.
echo Dashboard will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

python web/app.py

pause
