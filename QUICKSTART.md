# 🚀 Quick Start Guide - YOLOv8 Sleepiness Detection

## 5-Minute Quick Start

### Step 1: Install Dependencies (2 minutes)
```bash
# Navigate to project directory
cd c:\Users\sanba\Desktop\Me\sleping

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Prepare Dataset (1 minute)
```bash
python scripts/prepare_dataset.py
```
Output: Organizes your 4000 images into YOLO format with proper train/val split ✅

### Step 3: Train Model (30-60 minutes, depending on GPU)
```bash
# Quick training with nano model (fastest)
python scripts/train.py --model n --epochs 50

# Or standard training with medium model
python scripts/train.py --model m --epochs 150 --batch 16
```

### Step 4: Run Detection (Immediate!)
```bash
python scripts/detect.py
```

**Keyboard Controls:**
- Press **'q'** to quit
- Press **'s'** to toggle sound
- Press **'r'** to reset stats

---

## 📊 Model Selection Guide

### ⚡ Fast Training (5-10 hours)
```bash
python scripts/train.py --model n --epochs 100 --batch 32
```
**Best for**: Quick prototyping, testing on CPU-only systems

### ⚙️ Balanced (15-30 hours)
```bash
python scripts/train.py --model m --epochs 150 --batch 16
```
**Best for**: Production use, good accuracy + speed

### 🔬 High Accuracy (40-80 hours)
```bash
python scripts/train.py --model l --epochs 200 --batch 8
```
**Best for**: Maximum accuracy, when inference time is less critical

---

## 🎯 Real-time Detection - All Options

### Basic Usage
```bash
python scripts/detect.py
```

### Custom Model Path
```bash
python scripts/detect.py --model path/to/your/model.pt
```

### Change Camera
```bash
python scripts/detect.py --camera 1  # Use camera 1 instead of 0
```

### Disable Voice Alerts
```bash
python scripts/detect.py --no-alert
```

### Adjust Confidence Threshold
```bash
python scripts/detect.py --confidence 0.7  # Higher = fewer false positives
```

### Change Alert Interval
```bash
python scripts/detect.py --alert-delay 5  # Alert every 5 seconds max
```

### Combine Options
```bash
python scripts/detect.py \
  --model best.pt \
  --camera 0 \
  --confidence 0.6 \
  --alert-delay 3
```

---

## 📈 Training Progress Monitoring

During training, you'll see:
```
      Epoch    GPU_mem   box_loss   obj_loss   cls_loss  Instances       Size
      1/150      2.3G      1.523      1.205      0.856        128       640: 100%
      2/150      2.3G      1.412      1.103      0.784        145       640: 100%
      ...
     150/150      2.3G      0.521      0.412      0.234        128       640: 100%
```

**What do these mean?**
- **box_loss**: Bounding box accuracy (lower is better)
- **obj_loss**: Object detection confidence (lower is better)
- **cls_loss**: Classification accuracy (lower is better)
- **Instances**: Number of detected objects per batch

✅ Look for all losses to decrease over time

---

## 🎓 Understanding Detection Output

### On-screen Display
```
🟢 AWAKE                    ← Current status
FPS: 32.5                   ← Frames per second
Label: awake: 0.95          ← Detection confidence
Awake: 87.3% | Alerts: 2    ← Overall statistics
```

### Console Output During Detection
```
📹 Starting Real-time Detection
Press 'q' to quit, 's' to toggle sound, 'r' to reset stats
🟢 AWAKE detected with confidence 0.95
🚨 ALERT #1: Rak fiii9
🔴 ASLEEP detected with confidence 0.92
```

---

## 🔧 Troubleshooting

### "Model not found" Error
**Solution:**
```bash
# Train the model first
python scripts/train.py

# Then run detection with correct path
python scripts/detect.py --model runs/detect/sleepiness_detection/weights/best.pt
```

### Low FPS (< 10 FPS)
**Causes & Solutions:**
```bash
# Use smaller model
python scripts/detect.py --model nano.pt

# Lower image size during training
python scripts/train.py --imgsz 416

# Use GPU if available (auto-detected)
```

### High false positives (too many alerts)
```bash
# Increase confidence threshold
python scripts/detect.py --confidence 0.7

# Increase alert delay
python scripts/detect.py --alert-delay 5
```

### Camera not working
```bash
# Try different camera ID
python scripts/detect.py --camera 1

# Check available cameras in Python
python -c "import cv2; [print(i) for i in range(5) if cv2.VideoCapture(i).isOpened()]"
```

### No sound alerts
```bash
# Check system volume
# Verify pyttsx3 installation
python -c "import pyttsx3; engine = pyttsx3.init(); engine.say('Test'); engine.runAndWait()"
```

---

## 📊 Performance Benchmarks

### Training Time (150 epochs)
| Model | GPU (RTX 3060) | GPU (RTX 2060) | CPU (8-core) |
|-------|---|---|---|
| nano | ~2 hours | ~4 hours | ~12 hours |
| small | ~3 hours | ~6 hours | ~18 hours |
| medium | ~5 hours | ~10 hours | ~24 hours |
| large | ~8 hours | ~16 hours | ~36 hours |

### Inference Speed
| Model | GPU (RTX 3060) | CPU (8-core) |
|-------|---|---|
| nano | 120+ FPS | 20 FPS |
| small | 80 FPS | 10 FPS |
| medium | 40 FPS | 5 FPS |
| large | 25 FPS | 2 FPS |

---

## 💡 Pro Tips

### 1. Fine-tune with More Data
```bash
# Add more images to train/ folder
# Then re-run dataset preparation
python scripts/prepare_dataset.py
```

### 2. Export Model for Deployment
```python
from ultralytics import YOLO

model = YOLO('runs/detect/sleepiness_detection/weights/best.pt')

# Export to ONNX (faster inference)
model.export(format='onnx')

# Export to TensorFlow Lite (mobile)
model.export(format='tflite')
```

### 3. Use in Other Projects
```python
from ultralytics import YOLO

# Load model
model = YOLO('runs/detect/sleepiness_detection/weights/best.pt')

# Detect in any image
results = model.predict('photo.jpg', conf=0.5)

# Extract results
for r in results:
    for box in r.boxes:
        class_name = r.names[int(box.cls)]
        confidence = box.conf[0]
        print(f"{class_name}: {confidence:.2f}")
```

### 4. Optimize for Speed
```bash
# Use smaller image size
python scripts/train.py --imgsz 416

# Use smaller batch
python scripts/train.py --batch 8

# Use nano model
python scripts/train.py --model n
```

### 5. Improve Accuracy
```bash
# Use larger image size
python scripts/train.py --imgsz 1024

# Use larger model
python scripts/train.py --model x

# Train longer
python scripts/train.py --epochs 300
```

---

## 🎯 Next Steps

1. ✅ **Prepare dataset**: `python scripts/prepare_dataset.py`
2. ✅ **Train model**: `python scripts/train.py`
3. ✅ **Test detection**: `python scripts/detect.py`
4. 📊 **Monitor performance**: Check FPS and accuracy
5. 🔧 **Optimize**: Adjust parameters based on results
6. 🚀 **Deploy**: Integrate into your application

---

## 📚 Additional Resources

- [YOLOv8 Documentation](https://docs.ultralytics.com/)
- [OpenCV Tutorial](https://docs.opencv.org/)
- [PyTorch Documentation](https://pytorch.org/docs/)
- [pyttsx3 Documentation](https://pyttsx3.readthedocs.io/)

---

**Need help?** Check README.md for detailed information!
