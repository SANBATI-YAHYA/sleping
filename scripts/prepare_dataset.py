#!/usr/bin/env python3
"""
Dataset preparation script for YOLOv8 sleepiness detection model.
Organizes images and creates YOLO format labels.
"""

import os
import shutil
import cv2
from pathlib import Path
import numpy as np
from sklearn.model_selection import train_test_split

def prepare_dataset(raw_data_path, output_dataset_path, train_ratio=0.8, val_ratio=0.2):
    """
    Prepare dataset in YOLO format from raw images.
    
    Args:
        raw_data_path: Path to folder containing 'Closed_Eyes' and 'Open_Eyes' subdirectories
        output_dataset_path: Path to output YOLO dataset structure
        train_ratio: Ratio for training set (default 0.8)
        val_ratio: Ratio for validation set (default 0.2)
    """
    
    raw_data = Path(raw_data_path)
    output_data = Path(output_dataset_path)
    
    # Create necessary directories
    for split in ['train', 'val']:
        (output_data / 'images' / split).mkdir(parents=True, exist_ok=True)
        (output_data / 'labels' / split).mkdir(parents=True, exist_ok=True)
    
    # Class mapping
    classes = {'Open_Eyes': 0, 'Closed_Eyes': 1}
    
    print("📊 Preparing dataset for YOLO training...")
    print("=" * 60)
    
    # Collect all images with their class labels
    all_images = []
    
    for class_name, class_id in classes.items():
        class_path = raw_data / class_name
        
        if not class_path.exists():
            print(f"⚠️  Warning: {class_path} not found. Skipping...")
            continue
        
        # Get all image files
        image_files = list(class_path.glob('*.*'))
        image_files = [f for f in image_files if f.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']]
        
        print(f"✅ Found {len(image_files)} images for class '{class_name}'")
        
        # Add to collection with class label
        for img_file in image_files:
            all_images.append((img_file, class_id, class_name))
    
    print(f"=" * 60)
    print(f"\n📊 Total images collected: {len(all_images)}")
    
    if len(all_images) == 0:
        print("❌ No images found! Check your folder structure.")
        return
    
    # Split into train and val
    train_images, val_images = train_test_split(
        all_images,
        test_size=val_ratio,
        random_state=42
    )
    
    print(f"📁 Train images: {len(train_images)}")
    print(f"📁 Val images: {len(val_images)}")
    print()
    
    # Process training images
    print(f"Processing training images...")
    for idx, (img_path, class_id, class_name) in enumerate(train_images):
        if (idx + 1) % max(1, len(train_images) // 10) == 0:
            print(f"   Progress: {idx + 1}/{len(train_images)}")
        
        try:
            # Copy image
            dest_img = output_data / 'images' / 'train' / img_path.name
            shutil.copy2(img_path, dest_img)
            
            # Create YOLO format label
            label_path = output_data / 'labels' / 'train' / img_path.stem
            
            # Read image to get dimensions
            img = cv2.imread(str(img_path))
            if img is not None:
                # YOLO format: class_id center_x center_y width height (normalized 0-1)
                # For full image detection, box covers entire image with some margin
                center_x = 0.5
                center_y = 0.5
                box_width = 0.9  # 90% of image width
                box_height = 0.9  # 90% of image height
                
                with open(f"{label_path}.txt", 'w') as f:
                    f.write(f"{class_id} {center_x:.6f} {center_y:.6f} {box_width:.6f} {box_height:.6f}\n")
        except Exception as e:
            print(f"⚠️  Error processing {img_path}: {e}")
    
    # Process validation images
    print(f"Processing validation images...")
    for idx, (img_path, class_id, class_name) in enumerate(val_images):
        if (idx + 1) % max(1, len(val_images) // 10) == 0:
            print(f"   Progress: {idx + 1}/{len(val_images)}")
        
        try:
            # Copy image
            dest_img = output_data / 'images' / 'val' / img_path.name
            shutil.copy2(img_path, dest_img)
            
            # Create YOLO format label
            label_path = output_data / 'labels' / 'val' / img_path.stem
            
            # Read image to get dimensions
            img = cv2.imread(str(img_path))
            if img is not None:
                # YOLO format: class_id center_x center_y width height (normalized 0-1)
                center_x = 0.5
                center_y = 0.5
                box_width = 0.9
                box_height = 0.9
                
                with open(f"{label_path}.txt", 'w') as f:
                    f.write(f"{class_id} {center_x:.6f} {center_y:.6f} {box_width:.6f} {box_height:.6f}\n")
        except Exception as e:
            print(f"⚠️  Error processing {img_path}: {e}")
    
    print("\n" + "="*60)
    print("✅ Dataset preparation complete!")
    print("="*60)
    
    # Print statistics
    train_count = len(list((output_data / 'images' / 'train').glob('*.*')))
    val_count = len(list((output_data / 'images' / 'val').glob('*.*')))
    train_labels = len(list((output_data / 'labels' / 'train').glob('*.txt')))
    val_labels = len(list((output_data / 'labels' / 'val').glob('*.txt')))
    
    print(f"📊 Dataset Statistics:")
    print(f"   Training images: {train_count}")
    print(f"   Training labels: {train_labels}")
    print(f"   Validation images: {val_count}")
    print(f"   Validation labels: {val_labels}")
    print(f"   Total: {train_count + val_count}")
    print(f"\n📁 Output path: {output_data}")


if __name__ == '__main__':
    # Debug: Show current working directory
    import os
    print(f"Current working directory: {os.getcwd()}")
    print()
    
    # Check if train folder exists
    if not Path('train').exists():
        print("❌ ERROR: 'train' folder not found!")
        print("Make sure you're running this from the project root directory:")
        print("  cd c:\\Users\\sanba\\Desktop\\Me\\sleping")
        print("  python scripts/prepare_dataset.py")
        print()
        
        # List what's in current directory
        print("Files in current directory:")
        for item in os.listdir('.'):
            print(f"  - {item}")
        exit(1)
    
    # Check subfolders
    print("Checking train folder structure:")
    for item in os.listdir('train'):
        full_path = Path('train') / item
        if full_path.is_dir():
            file_count = len(list(full_path.glob('*.*')))
            print(f"  ✅ {item}/ - {file_count} files")
        else:
            print(f"  📄 {item}")
    
    print()
    
    raw_data_path = 'train'  # Your raw data folder
    output_dataset_path = 'dataset'  # Output YOLO dataset folder
    
    prepare_dataset(raw_data_path, output_dataset_path)
