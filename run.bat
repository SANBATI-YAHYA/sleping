@echo off
REM YOLOv8 Sleepiness Detection - Windows Quick Commands
REM

setlocal enabledelayedexpansion

:menu
cls
echo.
echo ========================================
echo   YOLOv8 Sleepiness Detection System
echo ========================================
echo.
echo 1. Setup (Install dependencies)
echo 2. Prepare Dataset
echo 3. Quick Train (Nano model, 50 epochs)
echo 4. Standard Train (Medium model, 150 epochs)
echo 5. Run Real-time Detection
echo 6. Open Documentation
echo 7. Exit
echo.
set /p choice=Enter your choice (1-7): 

if "%choice%"=="1" goto setup
if "%choice%"=="2" goto prepare
if "%choice%"=="3" goto train_quick
if "%choice%"=="4" goto train_standard
if "%choice%"=="5" goto detect
if "%choice%"=="6" goto docs
if "%choice%"=="7" goto end

echo Invalid choice!
timeout /t 2
goto menu

:setup
cls
echo.
echo Setting up Python environment...
echo.

if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Upgrading pip...
python -m pip install --upgrade pip

echo Installing PyTorch with CUDA support...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

echo Installing other dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo Setup complete!
echo ========================================
echo.
pause
goto menu

:prepare
cls
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Preparing dataset in YOLO format...
python scripts\prepare_dataset.py

echo.
pause
goto menu

:train_quick
cls
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting quick training (Nano model, 50 epochs)...
python scripts\train.py --model n --epochs 50 --batch 16

echo.
pause
goto menu

:train_standard
cls
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting standard training (Medium model, 150 epochs)...
python scripts\train.py --model m --epochs 150 --batch 16

echo.
pause
goto menu

:detect
cls
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting real-time detection...
echo Controls: 'q' = quit, 's' = toggle sound, 'r' = reset stats
echo.
python scripts\detect.py

echo.
pause
goto menu

:docs
start README.md
start QUICKSTART.md
goto menu

:end
echo.
echo Goodbye!
echo.
exit /b
