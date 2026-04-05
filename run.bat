@echo off
REM Sleepiness Detection - Windows Launcher
setlocal enabledelayedexpansion

:menu
cls
echo.
echo ========================================
echo   SLEEPINESS DETECTION SYSTEM
echo ========================================
echo.
echo 1. Setup (create venv + install deps)
echo 2. Prepare Dataset
echo 3. Quick Train (YOLOv8n, 50 epochs)
echo 4. Standard Train (YOLOv8m, 150 epochs)
echo 5. Run Standard Detection
echo 6. Run Advanced Detection
echo 7. Open README
echo 8. Exit
echo.
set /p choice=Enter your choice (1-8): 

if "%choice%"=="1" goto setup
if "%choice%"=="2" goto prepare
if "%choice%"=="3" goto train_quick
if "%choice%"=="4" goto train_standard
if "%choice%"=="5" goto detect_standard
if "%choice%"=="6" goto detect_advanced
if "%choice%"=="7" goto docs
if "%choice%"=="8" goto end

echo Invalid choice!
timeout /t 2 >nul
goto menu

:setup
cls
echo.
echo [SETUP] Preparing environment...
if not exist ".venv" (
    python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo [DONE] Setup complete.
pause
goto menu

:prepare
cls
if not exist ".venv\Scripts\activate.bat" goto no_venv
call .venv\Scripts\activate.bat
python scripts\prepare_dataset.py
pause
goto menu

:train_quick
cls
if not exist ".venv\Scripts\activate.bat" goto no_venv
call .venv\Scripts\activate.bat
python scripts\train.py --model n --epochs 50 --batch 16
pause
goto menu

:train_standard
cls
if not exist ".venv\Scripts\activate.bat" goto no_venv
call .venv\Scripts\activate.bat
python scripts\train.py --model m --epochs 150 --batch 16
pause
goto menu

:detect_standard
cls
if not exist ".venv\Scripts\activate.bat" goto no_venv
call .venv\Scripts\activate.bat
python scripts\detect.py --model best.pt --auto-camera
pause
goto menu

:detect_advanced
cls
if not exist ".venv\Scripts\activate.bat" goto no_venv
call .venv\Scripts\activate.bat
python sleepiness_detector_v2.py --model best.pt --auto-camera --smoothing 3
pause
goto menu

:no_venv
echo.
echo [ERROR] Virtual environment not found.
echo Run option 1 (Setup) first.
pause
goto menu

:docs
start README.md
goto menu

:end
echo.
echo Goodbye!
echo.
exit /b 0
