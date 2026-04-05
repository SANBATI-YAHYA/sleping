@echo off
REM Advanced Sleepiness Detection Launcher (MediaPipe + YOLOv8)
setlocal

echo.
echo ============================================================
echo   ADVANCED SLEEPINESS DETECTION - MediaPipe + YOLOv8
echo ============================================================
echo.

if not exist "best.pt" (
    echo [ERROR] best.pt not found in project root.
    echo Train first or copy your model to this folder.
    pause
    exit /b 1
)

if not exist "sleepiness_detector_v2.py" (
    echo [ERROR] sleepiness_detector_v2.py not found.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [INFO] .venv not found. Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip >nul
python -m pip install -r requirements.txt >nul

echo [INFO] Starting advanced detector...
echo [CONTROLS] Q=Quit, S=Toggle alert, R=Reset stats
echo.
python sleepiness_detector_v2.py --model best.pt --auto-camera --smoothing 3

pause
exit /b 0
