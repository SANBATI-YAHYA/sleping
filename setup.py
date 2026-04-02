#!/usr/bin/env python3
"""
Quick Setup and Verification Script
Helps install dependencies and verify the environment
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description=""):
    """Run shell command and report results."""
    print(f"\n📌 {description}")
    print(f"   $> {' '.join(cmd) if isinstance(cmd, list) else cmd}")
    print("-" * 60)
    
    try:
        if isinstance(cmd, str):
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        else:
            result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Success!")
            if result.stdout:
                print(result.stdout[:500])  # Print first 500 chars
            return True
        else:
            print(f"❌ Error: {result.stderr[:500]}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def check_python_version():
    """Check if Python version is >= 3.8."""
    version = sys.version_info
    print(f"🐍 Python Version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required!")
        return False
    
    print("✅ Python version OK")
    return True


def check_dependencies():
    """Check if key packages are installed."""
    packages = {
        'torch': 'PyTorch',
        'cv2': 'OpenCV',
        'ultralytics': 'YOLOv8',
        'pyttsx3': 'Text-to-Speech',
        'numpy': 'NumPy',
    }
    
    print("\n" + "=" * 60)
    print("🔍 Checking installed packages...")
    print("=" * 60)
    
    all_ok = True
    for package, name in packages.items():
        try:
            __import__(package)
            print(f"✅ {name:20s} - Installed")
        except ImportError:
            print(f"❌ {name:20s} - NOT installed")
            all_ok = False
    
    return all_ok


def install_dependencies():
    """Install required packages."""
    print("\n" + "=" * 60)
    print("📦 Installing dependencies...")
    print("=" * 60)
    
    # Check if running in virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Running in virtual environment")
    else:
        print("⚠️  Not in virtual environment (recommended)")
    
    # Upgrade pip
    print("\n1️⃣  Upgrading pip...")
    run_command([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'], "Upgrading pip")
    
    # Install PyTorch
    print("\n2️⃣  Installing PyTorch...")
    torch_cmd = [
        sys.executable, '-m', 'pip', 'install',
        'torch', 'torchvision', 'torchaudio',
        '--index-url', 'https://download.pytorch.org/whl/cu118'
    ]
    run_command(torch_cmd, "Installing PyTorch with CUDA support")
    
    # Install other requirements
    print("\n3️⃣  Installing other requirements...")
    req_file = Path(__file__).parent / 'requirements.txt'
    if req_file.exists():
        run_command([sys.executable, '-m', 'pip', 'install', '-r', str(req_file)], 
                   "Installing requirements from requirements.txt")
    else:
        print(f"⚠️  requirements.txt not found at {req_file}")


def verify_dataset():
    """Verify dataset structure."""
    print("\n" + "=" * 60)
    print("📊 Verifying dataset...")
    print("=" * 60)
    
    train_path = Path('train')
    
    if not train_path.exists():
        print("❌ 'train' directory not found")
        return False
    
    closed_eyes = train_path / 'Closed_Eyes'
    open_eyes = train_path / 'Open_Eyes'
    
    if not closed_eyes.exists():
        print("❌ 'train/Closed_Eyes' not found")
        return False
    
    if not open_eyes.exists():
        print("❌ 'train/Open_Eyes' not found")
        return False
    
    closed_count = len([f for f in closed_eyes.glob('*.*') if f.suffix.lower() in ['.jpg', '.jpeg', '.png']])
    open_count = len([f for f in open_eyes.glob('*.*') if f.suffix.lower() in ['.jpg', '.jpeg', '.png']])
    
    print(f"✅ Dataset structure OK")
    print(f"   ├─ Closed_Eyes: {closed_count} images")
    print(f"   └─ Open_Eyes: {open_count} images")
    print(f"   Total: {closed_count + open_count} images")
    
    return True


def test_camera():
    """Test if camera is accessible."""
    print("\n" + "=" * 60)
    print("📷 Testing camera...")
    print("=" * 60)
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot access camera (camera 0)")
            print("   Try: python scripts/detect.py --camera 1")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            print(f"✅ Camera OK - Resolution: {frame.shape[1]}x{frame.shape[0]}")
            return True
        else:
            print("❌ Cannot read frame from camera")
            return False
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def print_next_steps():
    """Print next steps."""
    print("\n" + "=" * 60)
    print("🚀 Next Steps")
    print("=" * 60)
    print("""
1. Prepare the dataset:
   python scripts/prepare_dataset.py

2. Train the model (this will take 30-60 minutes):
   python scripts/train.py --epochs 150 --batch 16 --model m

3. Run real-time detection:
   python scripts/detect.py

Commands with options:

   # Use specific model size (n=nano, s=small, m=medium, l=large, x=xlarge)
   python scripts/train.py --model s

   # Use GPU (if available)
   python scripts/detect.py --model runs/detect/sleepiness_detection/weights/best.pt

   # Disable voice alerts
   python scripts/detect.py --no-alert

   # Adjust confidence threshold
   python scripts/detect.py --confidence 0.6

For more information, see README.md
""")


def main():
    print("=" * 60)
    print("🎯 YOLOv8 Sleepiness Detection - Setup Wizard")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    if not deps_ok:
        print("\n" + "=" * 60)
        install_choice = input("Dependencies missing. Install now? (y/n): ").lower()
        
        if install_choice == 'y':
            install_dependencies()
            print("\nVerifying installation...")
            check_dependencies()
        else:
            print("⚠️  Some dependencies are missing. Install with: pip install -r requirements.txt")
    
    # Verify dataset
    dataset_ok = verify_dataset()
    
    if not dataset_ok:
        print("\n⚠️  Dataset verification failed!")
        print("Make sure you have 'train/Closed_Eyes' and 'train/Open_Eyes' directories with images")
    
    # Test camera
    print("\nTesting camera (optional, press Ctrl+C to skip)...")
    try:
        camera_ok = test_camera()
    except KeyboardInterrupt:
        print("\n⏭️  Skipped camera test")
        camera_ok = None
    
    # Print next steps
    print_next_steps()
    
    print("\n✅ Setup complete! You're ready to go!")
    print("=" * 60)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Setup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
