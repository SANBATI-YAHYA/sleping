# 🔧 Advanced Configuration Guide

## Custom Training Configurations

### Hyperparameter Tuning

Edit `scripts/train.py` in the `.train()` call section:

```python
results = model.train(
    # Data
    data=str(data_path),
    
    # Training parameters
    epochs=150,              # Number of training epochs
    batch=16,                # Batch size
    imgsz=640,               # Input image size
    device=0,                # GPU device ID (0, 1, 2...) or 'cpu'
    
    # Optimization
    patience=20,             # Early stopping patience
    optimizer='SGD',         # Optimizer: SGD, Adam, AdamW, RMSProp
    lr0=0.01,                # Initial learning rate
    lrf=0.01,                # Final learning rate (as fraction of lr0)
    momentum=0.937,          # SGD momentum
    weight_decay=0.0005,     # L2 weight decay
    
    # Data Augmentation
    augment=True,
    hsv_h=0.015,     # HSV hue augmentation
    hsv_s=0.7,       # HSV saturation augmentation
    hsv_v=0.4,       # HSV value augmentation
    degrees=10,      # Rotation ±degrees
    translate=0.1,   # Translation ±fraction
    scale=0.5,       # Scale 0.5-1.5
    flipud=0.5,      # Flip up-down probability
    fliplr=0.5,      # Flip left-right probability
    mosaic=1.0,      # Mosaic augmentation probability
    mixup=0.1,       # Mixup augmentation probability
    copy_paste=0.0,  # Copy-paste augmentation probability
    
    # Validation & Saving
    val=True,        # Enable validation
    save=True,       # Save checkpoints
    save_period=10,  # Save checkpoint every N epochs
    project='runs/detect',
    name='sleepiness_detection',
    exist_ok=False,
    
    # Augmentation Strategies
    perspective=0.0,         # Perspective transformation
    shear=0.0,               # Shear transformation
    flipud=0.5,              # Flip upside-down probability
    fliplr=0.5,              # Flip left-right probability
    bgr=0.0,                 # BGR probability
    
    # Loss & Metrics
    close_mosaic=10,         # Disable mosaic aug last N epochs
    
    # Callbacks
    verbose=True,
)
```

---

## Dataset Augmentation Strategies

### Light Augmentation (for clean data)
```python
augment=True,
hsv_h=0.01,
hsv_s=0.5,
hsv_v=0.2,
degrees=5,
translate=0.05,
scale=0.3,
flipud=0.0,
fliplr=0.5,
mosaic=0.5,
mixup=0.0,
```

### Heavy Augmentation (for small/noisy data)
```python
augment=True,
hsv_h=0.02,
hsv_s=0.9,
hsv_v=0.5,
degrees=15,
translate=0.2,
scale=0.7,
flipud=0.5,
fliplr=0.5,
mosaic=1.0,
mixup=0.2,
```

### Minimal Augmentation (for large clean data)
```python
augment=True,
hsv_h=0.005,
hsv_s=0.3,
hsv_v=0.1,
degrees=0,
translate=0.02,
scale=0.2,
flipud=0.0,
fliplr=0.5,
mosaic=0.2,
mixup=0.0,
```

---

## Custom Alert Messages

### In `scripts/detect.py`, find the `trigger_alert()` method:

```python
def trigger_alert(self):
    """Trigger sleepiness alert with voice notification."""
    current_time = time.time()
    
    if current_time - self.last_alert_time < self.alert_delay:
        return
    
    self.last_alert_time = current_time
    self.stats['alerts_triggered'] += 1
    
    # 🔊 Customize alert message here
    alert_text = "Rak fiii9"  # Change this!
    
    # Examples:
    # alert_text = "Wake up!"
    # alert_text = "استيقظ"  # Arabic
    # alert_text = "Réveille-toi"  # French
    # alert_text = "Спи нельзя"  # Russian
    # alert_text = "目を開いてください"  # Japanese
    
    logger.warning(f"🚨 ALERT #{self.stats['alerts_triggered']}: {alert_text}")
    self.speak(alert_text)
```

---

## TTS Configuration

### Modify speech rate, volume, and voice:

```python
# In SleepinessDetector.__init__()

# Initialize TTS engine
self.tts_engine = pyttsx3.init()

# Speech rate (50-300, default 200)
self.tts_engine.setProperty('rate', 150)  # Slower
# self.tts_engine.setProperty('rate', 250)  # Faster

# Volume (0.0-1.0, default 1.0)
self.tts_engine.setProperty('volume', 1.0)

# Voice selection (Windows specific)
voices = self.tts_engine.getProperty('voices')
# Use different voice:
# self.tts_engine.setProperty('voice', voices[0].id)  # Male voice
# self.tts_engine.setProperty('voice', voices[1].id)  # Female voice
```

---

## Detection Sensitivity Tuning

### In `scripts/detect.py`, adjust detection parameters:

```python
class SleepinessDetector:
    def __init__(self, model_path, confidence=0.5, voice_alert=True, alert_delay=3.0):
        # ...
        self.confidence = confidence  # Detection confidence (0.0-1.0)
        self.alert_delay = alert_delay  # Minimum seconds between alerts
        self.asleep_threshold = 10  # Frames to wait before alert
```

**Adjustment Guide:**

| Setting | Value | Effect |
|---------|-------|--------|
| `confidence` | **0.3** | Very sensitive (many false positives) |
| `confidence` | **0.5** | Balanced (default) |
| `confidence` | **0.7** | More selective (fewer alerts) |
| `asleep_threshold` | **5** | Alert faster |
| `asleep_threshold` | **10** | Balanced (default) |
| `asleep_threshold` | **20** | Alert slower, more stable |
| `alert_delay` | **1.0** | Alert every 1 second |
| `alert_delay` | **3.0** | Alert every 3 seconds (default) |
| `alert_delay` | **5.0** | Alert every 5 seconds |

---

## Performance Optimization

### Speed Optimization (Critical for Real-time)

```bash
# 1. Use smaller model
python scripts/train.py --model n --imgsz 416

# 2. During detection, use lower confidence
python scripts/detect.py --confidence 0.3 --model nano.pt

# 3. Reduce image resolution in detect.py
# Change in process_frame() method:
# frame = cv2.resize(frame, (320, 240))  # Before inference
```

### Accuracy Optimization

```bash
# 1. Use larger model and higher resolution
python scripts/train.py --model x --imgsz 1024

# 2. Use higher confidence during detection
python scripts/detect.py --confidence 0.7

# 3. Train with more epochs and smaller batch
python scripts/train.py --epochs 300 --batch 8
```

---

## Advanced Training Scripts

### Multi-GPU Training

```python
# scripts/train_multi_gpu.py
from ultralytics import YOLO

model = YOLO('yolov8m.pt')

results = model.train(
    data='dataset/data.yaml',
    epochs=150,
    batch=32,  # Batches per GPU
    device=[0, 1, 2],  # Train on GPUs 0, 1, 2
    workers=8,  # Dataloader workers
    cache='ram',  # Cache images in RAM for speed
)
```

### Training with Custom Loss Weights

```python
# Emphasize specific class
# scripts/train_custom_loss.py
from ultralytics import YOLO

model = YOLO('yolov8m.pt')

results = model.train(
    data='dataset/data.yaml',
    epochs=150,
    batch=16,
    device=0,
    # Weight for each loss component
    box=7.5,      # Box loss weight
    cls=1.0,      # Class loss weight
    dfl=1.5,      # DFL loss weight
)
```

---

## Monitoring Training

### Real-time Metrics

Tensorboard visualization:
```bash
tensorboard --logdir runs/detect/sleepiness_detection
```

Then open: `http://localhost:6006` in your browser

### Training Results Analysis

```python
# scripts/analyze_training.py
import pandas as pd
import matplotlib.pyplot as plt

# Load training results
results_df = pd.read_csv('runs/detect/sleepiness_detection/results.csv')

# Plot metrics
fig, axes = plt.subplots(2, 2, figsize=(15, 10))

axes[0, 0].plot(results_df['epoch'], results_df['train/box_loss'])
axes[0, 0].set_title('Box Loss')
axes[0, 0].set_ylabel('Loss')

axes[0, 1].plot(results_df['epoch'], results_df['train/cls_loss'])
axes[0, 1].set_title('Classification Loss')

axes[1, 0].plot(results_df['epoch'], results_df['metrics/mAP50'])
axes[1, 0].set_title('Validation mAP50')
axes[1, 0].set_ylabel('mAP')

axes[1, 1].plot(results_df['epoch'], results_df['metrics/precision'], label='Precision')
axes[1, 1].plot(results_df['epoch'], results_df['metrics/recall'], label='Recall')
axes[1, 1].set_title('Precision & Recall')
axes[1, 1].legend()

plt.tight_layout()
plt.savefig('training_analysis.png', dpi=150)
plt.show()
```

---

## Export for Deployment

### Export to Different Formats

```python
# scripts/export_model.py
from ultralytics import YOLO

model = YOLO('runs/detect/sleepiness_detection/weights/best.pt')

# ONNX (for C++ deployment)
model.export(format='onnx', opset=12)

# TensorFlow (for mobile/edge)
model.export(format='tflite', imgsz=320)

# CoreML (for iOS)
model.export(format='coreml')

# TorchScript (for C++ PyTorch)
model.export(format='torchscript')

# OpenVINO (for Intel optimization)
model.export(format='openvino')

print("✅ Models exported successfully!")
```

---

## Integration Examples

### Use in Web Application (Flask)

```python
# scripts/web_app.py
from ultralytics import YOLO
from flask import Flask, render_template, request, jsonify
import cv2
import base64
import io

app = Flask(__name__)
model = YOLO('runs/detect/sleepiness_detection/weights/best.pt')

@app.route('/detect', methods=['POST'])
def detect():
    data = request.get_json()
    
    # Decode image
    img_data = base64.b64decode(data['image'])
    img = cv2.imdecode(np.frombuffer(img_data, np.uint8), cv2.IMREAD_COLOR)
    
    # Run inference
    results = model(img, conf=0.5)
    
    # Extract predictions
    predictions = {
        'awake': 0,
        'asleep': 0,
        'confidence': 0
    }
    
    if results[0].boxes:
        for box in results[0].boxes:
            class_name = results[0].names[int(box.cls[0])]
            confidence = float(box.conf[0])
            
            if class_name == 'awake':
                predictions['awake'] = confidence
            else:
                predictions['asleep'] = confidence
            predictions['confidence'] = confidence
    
    return jsonify(predictions)

if __name__ == '__main__':
    app.run(debug=True)
```

### Use with OpenCV Video Writer

```python
# Save annotated video
import cv2
from ultralytics import YOLO

model = YOLO('best.pt')
cap = cv2.VideoCapture(0)

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('output.mp4', fourcc, 30.0, (640, 480))

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Inference
    results = model(frame)
    annotated = results[0].plot()
    
    # Write frame
    out.write(annotated)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()
cv2.destroyAllWindows()
```

---

## Performance Tuning Checklist

- [ ] Verify GPU utilization during training
- [ ] Monitor loss curves for convergence
- [ ] Check validation metrics regularly
- [ ] Compare different model sizes
- [ ] Test inference speed on target device
- [ ] Validate with edge cases
- [ ] Measure battery usage (if on mobile)
- [ ] Profile memory usage
- [ ] Test in various lighting conditions
- [ ] Verify alert triggering logic

---

## Common Issues & Solutions

### Issue: Training Loss Not Decreasing
**Solution:**
- Reduce learning rate: `lr0=0.001`
- Increase epochs: `epochs=200`
- Check data quality
- Verify correct data.yaml path

### Issue: Overfitting (High train loss, high val loss)
**Solution:**
- Enable more augmentation
- Reduce model size
- Add early stopping
- Increase training data

### Issue: Underfitting (Both losses high)
**Solution:**
- Use larger model
- Increase learning rate
- Train for more epochs
- Use better quality data

### Issue: GPU Out of Memory
**Solution:**
- Reduce batch size: `--batch 8`
- Reduce image size: `--imgsz 416`
- Use smaller model: `--model n`

---

**Need help? Refer to the troubleshooting sections in README.md**
