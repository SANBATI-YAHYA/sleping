# ✅ Setup Verification Checklist

Use this checklist to verify everything is set up correctly!

## Pre-Installation Checklist

- [ ] Python 3.8+ installed (`python --version`)
- [ ] Git installed (optional)
- [ ] 20GB free disk space
- [ ] 8GB+ RAM available
- [ ] GPU with 4GB+ VRAM (optional but recommended)
- [ ] Webcam connected and working

---

## Installation Checklist

- [ ] Clone/download project to `c:\Users\sanba\Desktop\Me\sleping\`
- [ ] Created virtual environment: `python -m venv venv`
- [ ] Activated venv: `venv\Scripts\activate`
- [ ] Installed dependencies: `pip install -r requirements.txt`
- [ ] Verified PyTorch installation:
  ```bash
  python -c "import torch; print(f'GPU available: {torch.cuda.is_available()}')"
  ```

---

## Dataset Checklist

- [ ] `train/Closed_Eyes/` folder contains 2000 images
- [ ] `train/Open_Eyes/` folder contains 2000 images
- [ ] Images are in common formats (.jpg, .png)
- [ ] Run `python scripts/prepare_dataset.py`
- [ ] **After running:**
  - [ ] `dataset/images/train/` has ~3200 images
  - [ ] `dataset/images/val/` has ~800 images
  - [ ] `dataset/labels/train/` has matching .txt files
  - [ ] `dataset/labels/val/` has matching .txt files
  - [ ] `dataset/data.yaml` exists with correct config

---

## Pre-Training Checklist

- [ ] Verify dataset was prepared correctly
- [ ] Check disk space: need ~10GB for training
- [ ] Monitor CPU/GPU (open Task Manager)
- [ ] Close unnecessary programs (free up RAM)
- [ ] Ensure good ventilation (if using GPU)

---

## Training Checklist

- [ ] Activated virtual environment
- [ ] Run training: `python scripts/train.py --model m --epochs 150`
- [ ] Monitor first 5 epochs:
  - [ ] No CUDA errors
  - [ ] Loss values decreasing
  - [ ] GPU/CPU utilization reasonable
- [ ] Check training runs:
  - [ ] `runs/detect/sleepiness_detection/` folder created
  - [ ] `weights/` folder with `last.pt`
  - [ ] `results.csv` file with metrics

---

## Post-Training Checklist

- [ ] Training completed ( completed all 150 epochs)
- [ ] Best model saved: `runs/detect/sleepiness_detection/weights/best.pt`
- [ ] Model file size: 49-135 MB (depending on size)
- [ ] Check training metrics:
  ```bash
  # Open results.csv and verify metrics improve
  ```

---

## Pre-Detection Checklist

- [ ] Model file exists: `runs/detect/sleepiness_detection/weights/best.pt`
- [ ] Webcam is connected
- [ ] Test webcam:
  ```bash
  python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"
  ```
- [ ] Should print: `True`

---

## Detection Checklist

- [ ] Activated virtual environment
- [ ] Run detection: `python scripts/detect.py`
- [ ] **When window opens:**
  - [ ] Webcam feed is visible
  - [ ] Your face is in frame
  - [ ] Bounding box appears around face
  - [ ] FPS > 10 displayed
- [ ] **When you close eyes:**
  - [ ] Box turns RED
  - [ ] Status shows "🔴 ASLEEP"
  - [ ] Confidence % changes
- [ ] **After ~10 asleep frames:**
  - [ ] Alert sound plays ("Rak fiii9")
  - [ ] Alert counter increments
- [ ] **Keyboard controls:**
  - [ ] 'q' quits the program
  - [ ] 's' toggles sound on/off
  - [ ] 'r' resets statistics

---

## System Performance Checklist

During detection, verify:

### GPU Systems
- [ ] GPU utilization: 30-80%
- [ ] GPU memory: 1-3GB used
- [ ] FPS: 30-60
- [ ] CPU utilization: 10-30%

### CPU Systems
- [ ] CPU utilization: 80-100% on all cores
- [ ] GPU memory: N/A
- [ ] FPS: 5-20 (Nano model)
- [ ] RAM usage: 3-5GB

---

## Troubleshooting Checklist

If something doesn't work, check:

### No sound alerts
- [ ] System volume is ON
- [ ] Speaker is connected
- [ ] pyttsx3 is installed: `pip install pyttsx3`
- [ ] Test TTS:
  ```bash
  python -c "import pyttsx3; e = pyttsx3.init(); e.say('test'); e.runAndWait()"
  ```

### Low FPS
- [ ] Using smaller model (nano/small)
- [ ] GPU has 4GB+ VRAM
- [ ] No other heavy programs running
- [ ] Image resolution is reasonable

### Camera issues
- [ ] Webcam is connected
- [ ] No other app using camera
- [ ] Try different camera ID:
  ```bash
  python scripts/detect.py --camera 1
  ```

### Training stuck
- [ ] Check GPU temperature (shouldn't exceed 85°C)
- [ ] Verify adequate disk space
- [ ] Check RAM usage (shouldn't exceed 90%)
- [ ] Reduce batch size: `--batch 8`

---

## Final Verification Tests

### Test 1: Can run detection?
```bash
python scripts/detect.py
# Should: Open window, show webcam, detect face
# Expected time: <5 seconds to load
# Expected FPS: >10
```

### Test 2: Does model exist?
```bash
python -c "from ultralytics import YOLO; YOLO('runs/detect/sleepiness_detection/weights/best.pt')"
# Should: Load without errors
```

### Test 3: Can detect awake/asleep correctly?
```
- Open your eyes: Box should be GREEN
- Close your eyes: Box should be RED after ~10 frames
- After 10 closed-eye frames: Audio alert should play
```

### Test 4: FPS Performance
```
- GPU system should achieve: 30-60 FPS
- CPU system should achieve: 5-20 FPS
- If lower, use smaller model: --model n
```

---

## Project Completion Checklist

### ✅ Core Components Ready
- [ ] Dataset prepared in YOLO format
- [ ] Training script functional
- [ ] Model trained and saved
- [ ] Detection script with real-time inference
- [ ] Voice alerts working

### ✅ Documentation Complete
- [ ] README.md (comprehensive guide)
- [ ] QUICKSTART.md (quick reference)
- [ ] ADVANCED_CONFIG.md (advanced options)
- [ ] VOICE_ALERTS.md (voice customization)
- [ ] GETTING_STARTED.md (step-by-step)
- [ ] IMPLEMENTATION_SUMMARY.md (overview)

### ✅ Functionality Verified
- [ ] Dataset preparation works
- [ ] Training completes successfully
- [ ] Detection runs in real-time
- [ ] Voice alerts trigger correctly
- [ ] All keyboard controls work

### ✅ Dependencies Installed
- [ ] PyTorch (torch, torchvision, torchaudio)
- [ ] YOLOv8 (ultralytics)
- [ ] OpenCV (cv2)
- [ ] Text-to-Speech (pyttsx3)
- [ ] Utilities (numpy, scikit-learn, pillow, etc.)

---

## What to Do If Checklist Fails

### ❌ Dataset preparation fails
1. Check all images are readable
2. Verify folder names match exactly: `Closed_Eyes`, `Open_Eyes`
3. Ensure images are in standard formats (.jpg, .png)
4. Try: `python scripts/prepare_dataset.py` again

### ❌ Training fails
1. Check CUDA/GPU availability
2. Reduce batch size: `--batch 8`
3. Try CPU-only: `--device cpu`
4. Check disk space (need ~20GB)

### ❌ Detection fails
1. Verify model exists
2. Check webcam works
3. Try different camera: `--camera 1`
4. Update OpenCV: `pip install --upgrade opencv-python`

### ❌ Alerts don't work
1. Test pyttsx3: `python setup.py` → option 5 (test)
2. Check system volume
3. Try different voice: Edit VOICE_ALERTS.md
4. Run without alerts: `--no-alert`

---

## Success Criteria

✅ **Project is complete when:**

1. **Data Preparation**
   - 3200 training images in `dataset/images/train/`
   - 800 validation images in `dataset/images/val/`
   - Matching labels in `dataset/labels/`

2. **Model Training**
   - Model trained for 150 epochs
   - Best model saved to `runs/detect/sleepiness_detection/weights/best.pt`
   - mAP50 > 0.85 achieved

3. **Real-time Detection**
   - Webcam window opens successfully
   - Detection runs at 30+ FPS (GPU) or 10+ FPS (CPU)
   - Bounding boxes correctly identify awake/asleep
   - Voice alerts trigger after detecting closed eyes

4. **All Features Working**
   - Live FPS counter
   - Confidence scores displayed
   - Statistics tracking
   - Interactive keyboard controls
   - Voice alerts customizable

---

## Performance Baseline Reference

If you see these metrics, everything is working optimally:

| Metric | Expected | Status |
|--------|----------|--------|
| Model load time | <5 seconds | ✅ |
| FPS (GPU) | 30-60 | ✅ |
| FPS (CPU) | 10-20 | ✅ |
| Alert latency | <1 second | ✅ |
| Memory usage | 2-5GB | ✅ |
| Accuracy on eyes | >90% | ✅ |

---

## Ready for Production?

Before deploying, ensure all these are checked:

- [ ] Model achieves >90% accuracy on test data
- [ ] Real-time performance is smooth (FPS stable)
- [ ] Voice alerts are clear and reliable
- [ ] Tested with different face angles
- [ ] Works in various lighting conditions
- [ ] No memory leaks after 1+ hour running
- [ ] Error handling for edge cases
- [ ] Documentation is complete

---

## After Everything Works

### Next Steps:
1. **Customize** alert messages for your language
2. **Validate** on different lighting conditions
3. **Optimize** for your specific hardware
4. **Deploy** to production use case
5. **Monitor** performance and accuracy
6. **Improve** with additional training data

---

## Support Resources

- **Questions?** Check README.md → Troubleshooting
- **Setup issues?** Run setup.py for guided setup
- **Customization?** See ADVANCED_CONFIG.md or VOICE_ALERTS.md
- **Not working?** See specific troubleshooting section above

---

**🎉 You've built a complete YOLOv8 sleepiness detection system!**

**All items checked? Congratulations! You're ready to detect sleepiness in real-time! 🚀**
