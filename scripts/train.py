#!/usr/bin/env python3
"""
YOLOv8 Training Script for Sleepiness Detection
Trains a YOLOv8 model to detect awake vs asleep states
"""

from ultralytics import YOLO
from pathlib import Path
import argparse
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]


def find_latest_checkpoint():
    """Return the most recent last.pt checkpoint under runs/detect."""
    candidates = list((ROOT_DIR / 'runs' / 'detect').glob('**/weights/last.pt'))
    if not candidates:
        return None
    return max(candidates, key=lambda p: p.stat().st_mtime)

def train_model(
    data_yaml,
    epochs=150,
    imgsz=640,
    batch_size=16,
    device=None,
    model_size='m',
    resume=False,
    checkpoint=None,
):
    """
    Train YOLOv8 model for sleepiness detection.
    
    Args:
        data_yaml: Path to data.yaml file
        epochs: Number of training epochs (default: 150)
        imgsz: Input image size (default: 640)
        batch_size: Batch size for training (default: 16)
        device: Device to use ('0' for GPU, 'cpu' for CPU, None for auto-detect)
        model_size: Model size - 'n' (nano), 's' (small), 'm' (medium), 'l' (large), 'x' (xlarge)
    """
    
    print("=" * 70)
    print("🚀 YOLOv8 Sleepiness Detection - Training")
    print("=" * 70)
    
    # Verify data.yaml exists
    data_path = Path(data_yaml)
    if not data_path.is_absolute():
        data_path = ROOT_DIR / data_path
    if not data_path.exists():
        print(f"❌ Error: {data_yaml} not found!")
        sys.exit(1)
    
    # Initialize model (fresh training or resume from checkpoint)
    if resume:
        checkpoint_path = Path(checkpoint) if checkpoint else find_latest_checkpoint()
        if checkpoint_path is None:
            print("❌ Error: No checkpoint found to resume from (last.pt not found).")
            sys.exit(1)
        if not checkpoint_path.is_absolute():
            checkpoint_path = ROOT_DIR / checkpoint_path
        if not checkpoint_path.exists():
            print(f"❌ Error: Checkpoint not found: {checkpoint_path}")
            sys.exit(1)

        print(f"\n♻️ Resuming training from: {checkpoint_path}")
        model = YOLO(str(checkpoint_path))
    else:
        print(f"\n📦 Loading YOLOv8{model_size} model...")
        model = YOLO(f'yolov8{model_size}.pt')
    
    # Set device
    if device is None:
        print("🔍 Auto-detecting device...")
        # Model will auto-detect
    else:
        print(f"📍 Using device: {device}")
    
    # Training parameters
    print(f"\n  Training Configuration:")
    print(f"   - Data config: {data_yaml}")
    print(f"   - Epochs: {epochs}")
    print(f"   - Image size: {imgsz}x{imgsz}")
    print(f"   - Batch size: {batch_size}")
    print(f"   - Model size: YOLOv8{model_size}")
    print(f"   - Resume: {'Yes' if resume else 'No'}")
    if resume:
        print(f"   - Checkpoint: {checkpoint_path}")
    print(f"   - Device: {device if device else 'Auto-detect'}")
    print()
    
    # Train the model
    print("🎯 Starting training...")
    print("-" * 70)
    
    if resume:
        # Resume uses the checkpoint's original training args/run folder.
        results = model.train(resume=True)
    else:
        project_dir = ROOT_DIR / 'runs' / 'detect'

        results = model.train(
            data=str(data_path),
            epochs=epochs,
            imgsz=imgsz,
            batch=batch_size,
            device=device,
            patience=20,  # Early stopping patience
            save=True,
            save_period=10,
            project=str(project_dir),
            name='sleepiness_detection',
            exist_ok=False,
            verbose=True,
            augment=True,  # Enable data augmentation
            hsv_h=0.015,  # HSV hue augmentation
            hsv_s=0.7,    # HSV saturation augmentation
            hsv_v=0.4,    # HSV value augmentation
            degrees=10,   # Rotation
            translate=0.1,  # Translation
            scale=0.5,    # Scale
            flipud=0.5,   # Flip upside-down
            fliplr=0.5,   # Flip left-right
            mosaic=1.0,   # Mosaic augmentation
            mixup=0.1,    # Mixup augmentation
            copy_paste=0.0,  # Copy-paste augmentation
        )
    
    print("-" * 70)
    print("\n✅ Training complete!")
    print(f"\n📊 Results Summary:")
    print(f"   - Best model: runs/detect/sleepiness_detection/weights/best.pt")
    print(f"   - Last model: runs/detect/sleepiness_detection/weights/last.pt")
    print(f"   - Metrics: runs/detect/sleepiness_detection/results.csv")
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description='Train YOLOv8 model for sleepiness detection'
    )
    parser.add_argument(
        '--data',
        type=str,
        default='dataset/data.yaml',
        help='Path to data.yaml file (default: dataset/data.yaml)'
    )
    parser.add_argument(
        '--epochs',
        type=int,
        default=150,
        help='Number of training epochs (default: 150)'
    )
    parser.add_argument(
        '--imgsz',
        type=int,
        default=640,
        help='Input image size (default: 640)'
    )
    parser.add_argument(
        '--batch',
        type=int,
        default=16,
        help='Batch size (default: 16)'
    )
    parser.add_argument(
        '--device',
        type=str,
        default=None,
        help='Device to use (e.g., "0" for GPU, "cpu" for CPU, default: auto)'
    )
    parser.add_argument(
        '--model',
        type=str,
        default='m',
        choices=['n', 's', 'm', 'l', 'x'],
        help='Model size: n(ano), s(mall), m(edium), l(arge), x(extra-large) (default: m)'
    )
    parser.add_argument(
        '--resume',
        action='store_true',
        help='Resume training from a previous checkpoint'
    )
    parser.add_argument(
        '--checkpoint',
        type=str,
        default=None,
        help='Path to checkpoint (.pt) for resume (default: latest last.pt under runs/detect)'
    )
    
    args = parser.parse_args()
    
    train_model(
        data_yaml=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch_size=args.batch,
        device=args.device,
        model_size=args.model,
        resume=args.resume,
        checkpoint=args.checkpoint,
    )


if __name__ == '__main__':
    main()
