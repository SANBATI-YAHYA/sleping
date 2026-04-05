@echo off
REM Windows Batch Script - Real-time Sleepiness Detection with Webcam
REM Place this file in the same folder as best.pt and test_with_webcam.py

echo.
echo ============================================================
echo ^ ^  SLEEPINESS DETECTION - WEBCAM TEST
echo ============================================================
echo.

REM Check if model exists
if not exist "best.pt" (
    echo [ERROR] best.pt not found in current folder!
    echo Please download the model file first.
    pause
    exit /b 1
)

REM Check if script exists
if not exist "test_with_webcam.py" (
    echo [ERROR] test_with_webcam.py not found!
    pause
    exit /b 1
)

REM Install dependencies if needed
echo [INFO] Checking dependencies...
pip show ultralytics >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing required packages...
    pip install ultralytics opencv-python pyttsx3 numpy
)

echo.
echo ============================================================
echo [INFO] Starting detection with camera...
echo [CONTROLS]
echo    Q = Quit
echo    S = Toggle voice alerts
echo    R = Reset statistics
echo ============================================================
echo.

REM Run with auto camera detection
python test_with_webcam.py --model best.pt --auto-camera

pause
