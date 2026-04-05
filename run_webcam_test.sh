#!/bin/bash
# Bash Script - Real-time Sleepiness Detection with Webcam
# Place this file in the same folder as best.pt and test_with_webcam.py
# Make executable: chmod +x run_webcam_test.sh

echo ""
echo "============================================================"
echo "   SLEEPINESS DETECTION - WEBCAM TEST"
echo "============================================================"
echo ""

# Check if model exists
if [ ! -f "best.pt" ]; then
    echo "[ERROR] best.pt not found in current folder!"
    echo "Please download the model file first."
    exit 1
fi

# Check if script exists
if [ ! -f "test_with_webcam.py" ]; then
    echo "[ERROR] test_with_webcam.py not found!"
    exit 1
fi

# Install dependencies if needed
echo "[INFO] Checking dependencies..."
python3 -c "import ultralytics" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[INFO] Installing required packages..."
    pip install ultralytics opencv-python pyttsx3 numpy
fi

echo ""
echo "============================================================"
echo "[INFO] Starting detection with camera..."
echo "[CONTROLS]"
echo "    Q = Quit"
echo "    S = Toggle voice alerts"
echo "    R = Reset statistics"
echo "============================================================"
echo ""

# Run with auto camera detection
python3 test_with_webcam.py --model best.pt --auto-camera

echo ""
echo "Thank you for testing!"
