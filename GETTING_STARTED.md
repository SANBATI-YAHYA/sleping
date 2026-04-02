# 🎬 Getting Started - Step-by-Step

## Option 1: Windows - Use the Launcher (Easiest! 🚀)

Simply double-click:
```
run.bat
```

You'll see an interactive menu. Choose what you want to do:
```
1. Setup (Install dependencies)
2. Prepare Dataset
3. Quick Train (Nano model, 50 epochs)
4. Standard Train (Medium model, 150 epochs)
5. Run Real-time Detection
6. Open Documentation
7. Exit
```

---

## Option 2: Command Line - Step by Step

### **Step 1: Setup Environment** (2 minutes)

```bash
# Navigate to project
cd c:\Users\sanba\Desktop\Me\sleping

# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

*Estimated time: 5-10 minutes (first time only)*

---

### **Step 2: Prepare Dataset** (1-2 minutes)

Convert your images to YOLO format:

```bash
python scripts/prepare_dataset.py
```

**What happens:**
```
📊 Preparing dataset for YOLO training...

🔍 Found 2000 images for class 'Open_Eyes'
📁 Processing 1600 training images...
📁 Processing 400 validation images...
✅ Processed class 'Open_Eyes' successfully!

🔍 Found 2000 images for class 'Closed_Eyes'
📁 Processing 1600 training images...
📁 Processing 400 validation images...
✅ Processed class 'Closed_Eyes' successfully!

✅ Dataset preparation complete!
📊 Dataset Statistics:
   Training images: 3200
   Validation images: 800
   Total: 4000
```

✅ **Done!** Your dataset is now in YOLO format at `dataset/`

---

### **Step 3: Train the Model** (30-60 hours depending on GPU)

**Option A: Fast Training** (5-10 hours, good starting point)
```bash
python scripts/train.py --model n --epochs 50
```

**Option B: Standard Training** (15-30 hours, recommended)
```bash
python scripts/train.py --model m --epochs 150 --batch 16
```

**Option C: High Accuracy** (40-80 hours, best results)
```bash
python scripts/train.py --model l --epochs 200 --batch 8
```

**What to expect during training:**
```
      Epoch    GPU_mem   box_loss   obj_loss   cls_loss  Instances       Size
      1/150      2.3G      1.523      1.205      0.856        128       640: 100%
      2/150      2.3G      1.412      1.103      0.784        145       640: 100%
      3/150      2.3G      1.301      1.002      0.712        152       640: 100%
      ...
    150/150      2.3G      0.521      0.412      0.234        128       640: 100%

✅ Training complete!
📊 Results Summary:
   - Best model: runs/detect/sleepiness_detection/weights/best.pt
   - Metrics: runs/detect/sleepiness_detection/results.csv
```

💡 **Tip**: Training happens in the background. You can close the terminal after ~2 minutes, training will continue. Check `runs/detect/sleepiness_detection/` for progress.

✅ **Done!** Your trained model is at `runs/detect/sleepiness_detection/weights/best.pt`

---

### **Step 4: Run Real-time Detection** (Immediate! ⚡)

```bash
python scripts/detect.py
```

**What you'll see:**
```
📹 Starting Real-time Detection
Press 'q' to quit, 's' to toggle sound, 'r' to reset stats

🟢 AWAKE detected
FPS: 32.5
Awake: 87.3% | Alerts: 0
```

A window opens showing your webcam with:
- 🟢 **Green box** = Eyes open (awake)
- 🔴 **Red box** = Eyes closed (asleep)
- Confidence percentage
- Real-time FPS
- Statistics

**Keyboard Controls:**
- **'q'** = Quit
- **'s'** = Toggle sound alerts on/off
- **'r'** = Reset statistics

✅ **Done!** Enjoy real-time detection!

---

## Advanced Options

### Train with Custom Settings

```bash
# Use GPU 0
python scripts/train.py --device 0

# Use CPU only
python scripts/train.py --device cpu

# Larger images for better accuracy
python scripts/train.py --imgsz 800

# Smaller batch for less memory
python scripts/train.py --batch 8

# Resume training from checkpoint
python scripts/train.py --resume
```

### Detection with Options

```bash
# Use custom model
python scripts/detect.py --model path/to/model.pt

# Different camera (try 1, 2, etc. if default doesn't work)
python scripts/detect.py --camera 1

# Disable voice alerts
python scripts/detect.py --no-alert

# Lower confidence (more detections)
python scripts/detect.py --confidence 0.3

# Combine options
python scripts/detect.py --model best.pt --confidence 0.6 --no-alert
```

---

## What if Something Goes Wrong?

### "ModuleNotFoundError" Error
```bash
# Reinstall packages
pip install --upgrade -r requirements.txt
```

### Camera Not Found
```bash
# Try different camera
python scripts/detect.py --camera 1

# Or check available cameras
python -c "import cv2; print([i for i in range(5) if cv2.VideoCapture(i).isOpened()])"
```

### GPU Out of Memory
```bash
# Use smaller model and lower resolution
python scripts/train.py --model n --imgsz 416 --batch 8
```

### No Sound Alerts
```bash
# Check system volume
# Test TTS: 
python -c "import pyttsx3; e = pyttsx3.init(); e.say('test'); e.runAndWait()"

# Run without alerts
python scripts/detect.py --no-alert
```

---

## Project Files Overview

```
📁 sleping/
│
├── 📄 README.md                 ← Start here for details
├── 📄 QUICKSTART.md             ← Quick reference
├── 📄 ADVANCED_CONFIG.md        ← Advanced options
├── 📄 VOICE_ALERTS.md           ← Customize alerts
├── 📄 IMPLEMENTATION_SUMMARY.md  ← Project overview
├── 📄 requirements.txt           ← Dependencies
│
├── 📂 scripts/
│   ├── prepare_dataset.py        ← Step 2: Prepare data
│   ├── train.py                  ← Step 3: Train model
│   └── detect.py                 ← Step 4: Real-time detection
│
├── 📂 dataset/
│   ├── images/train              ← Training images
│   ├── images/val                ← Validation images
│   ├── labels/train              ← Training labels
│   ├── labels/val                ← Validation labels
│   └── data.yaml                 ← YOLO config
│
├── 📂 train/                     ← Your original data
│   ├── Closed_Eyes/              ← 2000 images
│   └── Open_Eyes/                ← 2000 images
│
├── 📂 models/                    ← Trained models go here
└── 📂 runs/                      ← Training outputs (auto-created)
    └── detect/
        └── sleepiness_detection/
            ├── weights/
            │   ├── best.pt       ← Best model
            │   └── last.pt       ← Last checkpoint
            └── results.csv       ← Training metrics
```

---

## Training Timeline

### First Time Setup
- Create virtual environment: **5 min**
- Install dependencies: **5-15 min**
- Prepare dataset: **2 min**
- **Total: ~25 minutes**

### Training (per attempt)
- Nano model (50 epochs): **5-10 hours**
- Small model (100 epochs): **10-20 hours**
- Medium model (150 epochs): **15-40 hours**
- Large model (150 epochs): **30-80 hours**

### Testing Detection
- First run: **Instant** (model loads in ~5 seconds)
- Subsequent runs: **Instant** (model cached)

---

## Success Metrics

You'll know everything is working when:

✅ **Dataset Prep**
- Logs show 4000 total images processed
- `dataset/images/` has 3200 train + 800 val images
- `dataset/labels/` has matching .txt files

✅ **Training**
- Loss values decrease over epochs
- Validation metrics improve
- No CUDA errors
- Model saved to `runs/detect/sleepiness_detection/weights/best.pt`

✅ **Detection**
- Webcam window opens
- You see green/red boxes around face
- FPS counter > 10 (CPU) or > 30 (GPU)
- Alerts play when you close your eyes

---

## After Successfully Running Everything

### 1. **Optimize for Your Use Case**
- Adjust confidence thresholds
- Fine-tune alert triggers
- Customize alert messages

### 2. **Improve Accuracy**
- Add more training data
- Train with larger model
- Increase training epochs

### 3. **Deploy to Production**
- Export model to ONNX/TFLite
- Integrate into other apps
- Fine-tune for specific users

### 4. **Monitor Performance**
- Track detection accuracy
- Measure FPS consistency
- Collect false positive/negative data

---

## 🎯 Summary

| Step | Command | Time | Status |
|------|---------|------|--------|
| 1 Setup | `pip install -r requirements.txt` | ~15 min | ✅ One-time |
| 2 Prepare | `python scripts/prepare_dataset.py` | ~2 min | ✅ Automated |
| 3 Train | `python scripts/train.py` | 5-80 hrs | ✅ Starting now! |
| 4 Detect | `python scripts/detect.py` | Instant | ✅ Ready to test |

---

## Need More Help?

1. **For basics**: Read README.md
2. **For quick reference**: Read QUICKSTART.md
3. **For advanced options**: Read ADVANCED_CONFIG.md
4. **For voice customization**: Read VOICE_ALERTS.md
5. **For troubleshooting**: Check README.md → Troubleshooting section

---

**Let's get started! Run one of the commands above and watch your AI model come to life! 🚀**

Remember:
- First setup takes ~25 minutes
- Training takes 5-80 hours (run overnight!)
- Detection is instant and fun!

**Good luck! 😊**
