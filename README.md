# 🚀 YOLOv8 Real-time Sleepiness Detection System

A comprehensive AI-powered system to detect whether a person is awake or asleep using YOLOv8 and real-time webcam feed with offline voice alerts.

## 🎯 Features

- **Real-time Detection**: 30+ FPS detection using YOLOv8
- **Two-class Classification**: 
  - 🟢 **Awake** (Eyes Open)
  - 🔴 **Asleep** (Eyes Closed)
- **Voice Alerts**: Offline TTS with customizable alert messages
- **Local Processing**: No cloud required, runs entirely on your PC
- **GPU/CPU Support**: Automatic detection with GPU acceleration (optional)
- **Statistical Tracking**: Real-time FPS, detection rates, and alert counts
- **Interactive Controls**: Toggle alerts, reset stats, adjust confidence on-the-fly

## 📋 Requirements

### Hardware
- PC with web camera
- **GPU**: NVIDIA CUDA-capable GPU (recommended for 30+ FPS)
- **CPU**: Multi-core processor (8+ cores recommended)
- **RAM**: 8GB minimum, 16GB recommended

### Software
- Python 3.8+
- CUDA Toolkit 11.8+ (for GPU support, optional)
- cuDNN (for GPU support, optional)

## 📁 Project Structure

```
.
├── train/                    # (Your raw dataset)
│   ├── Closed_Eyes/         # 2000 images of closed eyes
│   └── Open_Eyes/           # 2000 images of open eyes
│
├── dataset/                 # YOLO format dataset (generated)
│   ├── images/
│   │   ├── train/
│   │   └── val/
│   ├── labels/
│   │   ├── train/
│   │   └── val/
│   └── data.yaml            # YOLO configuration
│
├── models/                  # Trained models storage
│
├── scripts/
│   ├── prepare_dataset.py   # Dataset preparation
│   ├── train.py             # Training script
│   └── detect.py            # Real-time detection
│
├── runs/                    # Training outputs (auto-generated)
│   └── detect/
│       └── sleepiness_detection/
│           └── weights/
│               ├── best.pt  # Best model
│               └── last.pt  # Last checkpoint
│
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment (optional but recommended)
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/Mac

# Install requirements
pip install -r requirements.txt
```

### 2. Prepare Dataset

```bash
cd scripts
python prepare_dataset.py
cd ..
```

This will:
- Organize images from `train/` folder into YOLO format
- Split data into 80% training and 20% validation
- Create YOLO format labels for each image
- Output to `dataset/` folder

**Expected output:**
```
📊 Dataset preparation complete!
   Training images: 3200
   Validation images: 800
   Total: 4000
```

### 3. Train the Model

```bash
python scripts/train.py --epochs 150 --batch 16 -model m
```

**Parameters:**
- `--epochs`: Number of training epochs (default: 150)
- `--batch`: Batch size (default: 16)
- `--model`: Model size - n(ano), s(mall), m(edium), l(arge), x(xlarge) (default: m)
- `--imgsz`: Input image size (default: 640)
- `--device`: Device - '0' for GPU, 'cpu' for CPU (default: auto-detect)
- `--data`: Path to data.yaml (default: dataset/data.yaml)

**Training output:**
- Best model: `runs/detect/sleepiness_detection/weights/best.pt`
- Metrics: `runs/detect/sleepiness_detection/results.csv`
- Duration: ~30-60 minutes depending on hardware

### 4. Run Real-time Detection

```bash
python scripts/detect.py --model runs/detect/sleepiness_detection/weights/best.pt
```

**Parameters:**
- `--model`: Path to trained model (default: runs/detect/sleepiness_detection/weights/best.pt)
- `--confidence`: Confidence threshold (default: 0.5)
- `--camera`: Camera ID (default: 0)
- `--no-alert`: Disable voice alerts
- `--alert-delay`: Delay between alerts in seconds (default: 3.0)

**Keyboard Controls:**
- **'q'**: Quit
- **'s'**: Toggle sound alerts on/off
- **'r'**: Reset statistics

## 📊 Model Information

### YOLOv8 Variants

| Model | Size | Speed (CPU) | Speed (GPU) | mAP |
|-------|------|------------|------------|-----|
| YOLOv8n | 6.3M | 50ms | 1ms | 37.3 |
| YOLOv8s | 22.5M | 60ms | 1.5ms | 44.9 |
| YOLOv8m (default) | 49.2M | 100ms | 2.8ms | 50.2 |
| YOLOv8l | 83.7M | 155ms | 4.4ms | 52.9 |
| YOLOv8x | 135.4M | 235ms | 6.1ms | 53.9 |

**Recommendation:**
- **CPU-only**: Use 'n' or 's' model
- **GPU (2GB+ VRAM)**: Use 'm' model
- **GPU (6GB+ VRAM)**: Use 'l' or 'x' model

## 🎓 Dataset Details

### Current Dataset
- **Total Images**: 4000 (2000 open eyes + 2000 closed eyes)
- **Classes**: 2 (awake, asleep)
- **Format**: YOLO (bounding box + class label)
- **Split**: 80% train (3200) / 20% validation (800)

### YOLO Label Format
Each image has a corresponding `.txt` file with format:
```
<class_id> <center_x> <center_y> <width> <height>
```
Where:
- `class_id`: 0 = awake, 1 = asleep
- All coordinates are normalized (0-1)

Example:
```
0 0.5 0.5 0.9 0.9  # Awake - bounding box centered, 90% of image
```

## 📈 Training Configuration

### Data Augmentation
- **Horizontal flip**: 50%
- **Vertical flip**: 50%
- **Rotation**: ±10°
- **Scale**: 0.5-1.5x
- **HSV**: Hue ±15%, Saturation ×0.7, Value ×0.4
- **Mosaic**: 100%
- **Mixup**: 10%

### Training Hyperparameters
- **Optimizer**: SGD
- **Learning rate**: 0.01 (with cosine annealing)
- **Early stopping**: Patience 20 epochs
- **Image size**: 640×640 pixels
- **IoU threshold**: 0.5

## 🔊 Voice Alerts

### Alert Text
Default alert message: **"Rak fiii9"** (Wake up! in Arabic)

### Customization
Edit `scripts/detect.py` in the `trigger_alert()` method:
```python
alert_text = "Rak fiii9"  # Change this line
```

### TTS Engine Settings
```python
self.tts_engine.setProperty('rate', 150)    # Speech rate (50-300)
self.tts_engine.setProperty('volume', 1.0)  # Volume (0.0-1.0)
```

## 📊 Performance Optimization

### For Better Accuracy
1. **Increase training epochs** to 200+
2. **Use larger model** (l or x variant)
3. **Increase image size** to 800 or 1024
4. **Add more training data** if possible
5. **Adjust confidence threshold** based on results

### For Faster Performance
1. **Use smaller model** (n or s variant)
2. **Reduce image size** to 416 or 320
3. **Decrease batch size** during inference
4. **Enable GPU acceleration**
5. **Reduce asleep_threshold** in detect.py

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'torch'"
**Solution**: Reinstall PyTorch
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Issue: "CUDA out of memory"
**Solution**: 
- Use smaller model ('n' or 's')
- Reduce batch size (--batch 8)
- Reduce image size (--imgsz 416)

### Issue: "Camera not found"
**Solution**:
```bash
# List available cameras
python -c "import cv2; print(cv2.getCameraNumbers())"
# Use specific camera
python scripts/detect.py --camera 1  # Try camera 1, 2, etc.
```

### Issue: Voice alerts not working
**Solution**:
- Check system volume
- Try different voice/rate settings
- Or disable alerts: `python scripts/detect.py --no-alert`

## 📚 Additional Resources

### Training Tips
- **More data**: Add more eye images to improve accuracy
- **Different angles**: Include images from various head angles
- **Different lighting**: Include images under different lighting conditions
- **Different faces**: Diverse facial features improve generalization

### Model Export
```python
from ultralytics import YOLO
model = YOLO('runs/detect/sleepiness_detection/weights/best.pt')
model.export(format='onnx')  # Export to ONNX
model.export(format='tflite')  # Export to TFLite
model.export(format='torchscript')  # Export to TorchScript
```

### Integration into Other Applications
```python
from ultralytics import YOLO

# Load model
model = YOLO('runs/detect/sleepiness_detection/weights/best.pt')

# Predict on image
results = model.predict('frame.jpg', conf=0.5)

# Predict on video
results = model.predict('video.mp4', conf=0.5)

# Access results
for result in results:
    boxes = result.boxes
    for box in boxes:
        class_id = int(box.cls[0])
        confidence = box.conf[0]
        print(f"Class: {class_id}, Confidence: {confidence:.2f}")
```

## 📝 Performance Metrics

### Expected Results (with good dataset)
- **Train mAP50**: 0.95+
- **Val mAP50**: 0.92+
- **Precision**: 0.90+
- **Recall**: 0.88+

### Real-time Performance
- **FPS on GPU**: 30-60 FPS
- **FPS on CPU**: 5-15 FPS (depends on model size)
- **Latency**: <50ms per frame on GPU

## 🔐 Privacy & Security

✅ **100% Local Processing**
- No data sent to cloud
- No internet required
- Your camera feed never leaves your PC
- All processing happens offline

## 📜 License

This project uses YOLOv8 (AGPL-3.0) and other open-source libraries.

## 🤝 Contributing

Feel free to:
- Improve dataset quality
- Optimize performance
- Add new features
- Report issues

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the log output
3. Try different parameters
4. Check YOLOv8 documentation: https://docs.ultralytics.com/

---

**Happy detecting! Stay alert! 😴👀**
