# 😴 Real-Time Sleepiness Detection (YOLOv8)

A practical computer-vision project for detecting **awake** vs **asleep** eye state in real time using webcam input.

Built with:
- **YOLOv8** (eye-state classification)
- **OpenCV** (video pipeline)
- **MediaPipe** (advanced mode face localization)
- **pyttsx3** (offline voice alerts)

---

## 📸 Demo Preview

![Sleepiness detection demo](image.png)

---

## ✨ What You Get

- Real-time webcam detection
- Two detection modes:
  - **Standard** (`scripts/detect.py`)
  - **Advanced** (`sleepiness_detector_v2.py`) with MediaPipe + smoothing
- Offline voice alert when drowsiness persists
- Camera auto-detection support
- Training pipeline for your own model

---

## 🧱 Clean Project Structure

```text
.
├── README.md
├── requirements.txt
├── run.bat
├── run_advanced_detector.bat
│
├── scripts/
│   ├── prepare_dataset.py
│   ├── train.py
│   └── detect.py
│
├── sleepiness_detector_v2.py
├── dataset/
├── models/
├── runs/                      # auto-generated training/inference outputs
│
├── best.pt                    # trained/custom model (optional)
└── yolov8n.pt                 # base model weight (optional)
```

---

## ⚡ Quick Start (Windows)

1. Install dependencies:
   - Use `run.bat` → **Setup**
   - or manually install from `requirements.txt`

2. Prepare dataset (if training your own model):
   - Use `run.bat` → **Prepare Dataset**

3. Train model:
   - Use `run.bat` → **Quick Train** or **Standard Train**

4. Run detection:
   - Standard mode: `run.bat` → **Run Standard Detection**
   - Advanced mode: run `run_advanced_detector.bat`

---

## 🧪 Main Scripts

### `scripts/prepare_dataset.py`
Creates YOLO-format dataset from:
- `train/Open_Eyes`
- `train/Closed_Eyes`

### `scripts/train.py`
Trains YOLOv8 model for 2 classes:
- `0 = awake`
- `1 = asleep`

### `scripts/detect.py`
Standard real-time detector:
- webcam / file / stream support
- confidence threshold + alert delay

### `sleepiness_detector_v2.py`
Advanced detector:
- MediaPipe face detection
- largest-face tracking
- smoothing on consecutive sleepy frames

---

## 🎮 Runtime Controls

When the detector window is open:
- `Q` → Quit
- `S` → Toggle voice alerts
- `R` → Reset session stats

---

## 📚 Additional Documentation

This repository still contains specialized guides (quickstarts, advanced config, verification notes) in the project root.
Start with:
- `QUICKSTART.md`
- `GETTING_STARTED.md`
- `ADVANCED_DETECTOR_README.md`

---

## 🔒 Privacy

All processing is local on your machine.
No cloud inference is required by default.

---

## 🛠️ Requirements

See `requirements.txt`.

Recommended:
- Python 3.9+
- Webcam
- NVIDIA GPU (optional, for higher FPS)

---

