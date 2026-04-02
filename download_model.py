#!/usr/bin/env python3
"""
Download YOLOv8 nano pre-trained model to current directory
"""

from ultralytics import YOLO
from pathlib import Path

model_path = Path('yolov8n.pt')

print("📥 Downloading YOLOv8 Nano model...")
model = YOLO('yolov8n.pt')  # Auto-downloads to current directory
print(f"✅ Model saved to: {model_path.absolute()}")
print(f"📊 Model size: {model_path.stat().st_size / (1024**2):.1f} MB")
