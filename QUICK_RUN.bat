@echo off
echo ========================================
echo Oil Spill Detection System - Quick Run
echo ========================================
echo.

cd /d "%~dp0"

echo Step 1: Checking if models are trained...
if not exist "data\models\isolation_forest_model.pkl" (
    echo Models not found. Training models...
    python train_models.py
    if errorlevel 1 (
        echo ERROR: Model training failed!
        pause
        exit /b 1
    )
    echo.
) else (
    echo Models found. Skipping training.
    echo.
)

echo Step 2: Running detection...
python run_detection.py
if errorlevel 1 (
    echo ERROR: Detection failed!
    pause
    exit /b 1
)
echo.

echo Step 3: Starting web dashboard...
echo Open your browser to: http://localhost:5000
echo Press Ctrl+C to stop the web server
echo.
python web/app.py

pause
