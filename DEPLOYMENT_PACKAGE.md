# 📦 Complete Package - Everything You Need

## 🎯 What to Download (3 files)

### 1. **Model File** (Essential - 18 MB)
- **Path**: `runs/detect/sleepiness_detection3/weights/best.pt`
- **Size**: 18 MB
- **What it is**: Your trained YOLOv8 model with 99.95% accuracy

### 2. **Main Script** (Essential)
- **Path**: `test_with_webcam.py`
- **What it is**: Ready-to-run Python script for webcam testing

### 3. **Helper Scripts** (Optional but recommended)

**For Windows users:**
- **Path**: `run_webcam_test.bat`
- **Usage**: Double-click to run!

**For Mac/Linux users:**
- **Path**: `run_webcam_test.sh`
- **Usage**: `chmod +x run_webcam_test.sh` then `./run_webcam_test.sh`

---

## 📁 Setup on Your PC

### Step 1: Create a Folder
```
Create folder: sleepiness-detector
```

### Step 2: Download Files
Put these 3 files in your folder:
```
sleepiness-detector/
├── best.pt                  ← Model (18 MB)
├── test_with_webcam.py      ← Main script
└── run_webcam_test.bat      ← Windows only (double-click to run)
```

**OR for Mac/Linux:**
```
sleepiness-detector/
├── best.pt                  ← Model (18 MB)
├── test_with_webcam.py      ← Main script
└── run_webcam_test.sh       ← Mac/Linux (make executable and run)
```

### Step 3: Install Dependencies (One Time)

**On Windows:**
```bash
pip install ultralytics opencv-python pyttsx3 numpy
```

**On Mac:**
```bash
pip3 install ultralytics opencv-python pyttsx3 numpy
```

**On Linux:**
```bash
pip install ultralytics opencv-python pyttsx3 numpy
```

### Step 4: Run!

**Windows** - Double-click: `run_webcam_test.bat` ✨

**Mac/Linux** - Command line:
```bash
chmod +x run_webcam_test.sh
./run_webcam_test.sh
```

**Or directly with Python:**
```bash
python test_with_webcam.py --model best.pt --auto-camera
```

---

## 🎮 Usage Examples

### Auto-detect camera (easiest)
```bash
python test_with_webcam.py --model best.pt --auto-camera
```

### Specific camera
```bash
python test_with_webcam.py --model best.pt --camera 0
```

### Custom settings
```bash
python test_with_webcam.py --model best.pt --camera 0 --confidence 0.6 --alert-delay 2.0
```

### Disable alerts (testing)
```bash
python test_with_webcam.py --model best.pt --camera 0 --no-alert
```

---

## 📊 What Happens When You Run

1. **Model loads** (takes 2-3 seconds)
2. **Webcam opens** - You see yourself on screen
3. **Detection starts** - Live detection with bounding boxes
   - 🟢 **GREEN box** = AWAKE (eyes open)
   - 🔴 **RED box** = ASLEEP (eyes closed)
4. **Voice alerts** trigger automatically when you appear asleep
5. **Statistics** update in real-time (FPS, accuracy %)

---

## 🔊 Customization

### Change Alert Message

Edit `test_with_webcam.py`, find this line ~155:
```python
alert_text = "Wake up!"
```

Change to what you want:
```python
alert_text = "Wake up!"           # English
alert_text = "استيقظ"             # Arabic
alert_text = "Alert!"             # Short
alert_text = "Beep!"              # Beep sound
```

---

## 🎮 Keyboard Controls

While running:

| Key | Action |
|-----|--------|
| **Q** | Quit the program |
| **S** | Toggle voice alerts ON/OFF |
| **R** | Reset all statistics |

---

## ✅ Verification Checklist

Before running:
- [ ] Downloaded `best.pt` (18 MB)
- [ ] Downloaded `test_with_webcam.py`
- [ ] Both files in same folder
- [ ] Installed pip packages
- [ ] Webcam is plugged in
- [ ] Webcam works (test in camera app)

---

## 🚀 Quick Commands Cheat Sheet

```bash
# Install dependencies (Windows)
pip install ultralytics opencv-python pyttsx3 numpy

# Auto-detect camera
python test_with_webcam.py --model best.pt --auto-camera

# Try camera 0
python test_with_webcam.py --model best.pt --camera 0

# Try camera 1 (if 0 doesn't work)
python test_with_webcam.py --model best.pt --camera 1

# With custom settings
python test_with_webcam.py --model best.pt --camera 0 --confidence 0.6 --alert-delay 2.0

# Without voice (testing)
python test_with_webcam.py --model best.pt --camera 0 --no-alert
```

---

## 📈 Model Performance

| Metric | Value |
|--------|-------|
| **Accuracy** | 99.95% ✨ |
| **mAP50-95** | 0.9895 |
| **Precision** | 0.9996 |
| **Recall** | 1.0 |
| **Processing Speed** | 30+ FPS |

---

## 🔧 Troubleshooting

### "Camera not found"
```bash
# Use auto-camera detection
python test_with_webcam.py --model best.pt --auto-camera
```

### "ModuleNotFoundError: No module named 'ultralytics'"
```bash
pip install --upgrade ultralytics opencv-python pyttsx3 numpy
```

### "No voice alerts"
```bash
# Reinstall TTS engine
pip install --upgrade pyttsx3

# Test it:
python -c "import pyttsx3; pyttsx3.init().say('test'); print('Success')"
```

### "Model file not found"
Make sure `best.pt` is in the same folder as `test_with_webcam.py`

### "Low FPS"
- Improve lighting in your room
- Check your camera resolution settings
- Close other applications

---

## 🆘 Support

If you have issues:
1. Make sure all files are in same folder
2. Verify webcam works in your camera app
3. Install dependencies with: `pip install --upgrade ultralytics opencv-python pyttsx3`
4. Try: `python test_with_webcam.py --model best.pt --auto-camera`

---

## 📝 File Descriptions

| File | Purpose |
|------|---------|
| `best.pt` | Your trained YOLOv8 model |
| `test_with_webcam.py` | Main detection script |
| `run_webcam_test.bat` | Windows launcher (double-click) |
| `run_webcam_test.sh` | Mac/Linux launcher |

---

## 🎉 You're Ready!

Your complete sleepiness detection system with **99.95% accuracy** is ready to use!

1. Get the 3 files
2. Put them in a folder
3. Install dependencies (`pip install ...`)
4. Run the script
5. See real-time detection with voice alerts!

**Enjoy testing with your camera!** 📷🎯
