# Advanced Detector - Quick Setup

## 🚀 One-Click Start (Windows)

Simply run:
```
run_advanced_detector.bat
```

This will:
1. ✅ Check for dependencies
2. ✅ Install mediapipe if needed
3. ✅ Auto-detect your webcam
4. ✅ Start real-time sleepiness detection

## 💻 Manual Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Detector
```bash
python sleepiness_detector_v2.py --model best.pt --auto-camera
```

## ⚙️ Configuration Examples

### Basic Usage (Auto Camera)
```bash
python sleepiness_detector_v2.py --model best.pt --auto-camera
```

### Specific Camera
```bash
python sleepiness_detector_v2.py --model best.pt --source 0
```

### Video File
```bash
python sleepiness_detector_v2.py --model best.pt --source "path/to/video.mp4"
```

### Sensitive Detection (Alert Faster)
```bash
python sleepiness_detector_v2.py --model best.pt --auto-camera --smoothing 2 --confidence 0.5
```

### Robust Detection (Fewer False Positives)
```bash
python sleepiness_detector_v2.py --model best.pt --auto-camera --smoothing 5 --confidence 0.85
```

## 🎮 Controls During Execution

| Key | Action |
|-----|--------|
| **Q** | Quit |
| **S** | Toggle Sound |
| **R** | Reset Stats |

## 📊 What You'll See

- **Green Box**: Awake state ✅
- **Red Box**: Asleep state ⚠️  
- **FPS Counter**: Real-time performance
- **Statistics**: Awake %, Alert count
- **Console Output**: Detailed logs

## 🔧 Key Parameters

```
--confidence 0.7          # Threshold for "asleep" classification
--smoothing 3             # Consecutive frames before alert (3 = ~0.1 sec)
--alert-delay 3.0         # Seconds between alerts
--face-confidence 0.5     # Face detection threshold
```

## ⚡ Performance

- **FPS**: 25-40 FPS on mid-range hardware
- **Latency**: ~30-50ms per frame
- **Memory**: ~500MB-1GB RAM
- **CPU Usage**: 30-60% on single core

## 📖 Full Documentation

See `ADVANCED_DETECTOR_README.md` for complete details.

---

**Ready to start?** Run: `run_advanced_detector.bat` ▶️
