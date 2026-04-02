#!/usr/bin/env python3
"""
Fix dataset structure and create YOLO labels
"""

import os
import shutil
import cv2
from pathlib import Path
from sklearn.model_selection import train_test_split

def fix_dataset():
    """Move images and create YOLO labels"""
    
    dataset_path = Path('dataset')
    images_train = dataset_path / 'images' / 'train'
    labels_train = dataset_path / 'labels' / 'train'
    labels_val = dataset_path / 'labels' / 'val'
    
    print("🔧 Fixing dataset structure...\n")
    
    # Collect all images with class labels
    all_images = []
    
    # From Closed_Eyes subfolder
    closed_eyes_path = images_train / 'Closed_Eyes'
    if closed_eyes_path.exists():
        for img_file in closed_eyes_path.glob('*.*'):
            if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                all_images.append((img_file, 1, 'asleep'))  # class 1 = asleep
    
    # From Open_Eyes subfolder
    open_eyes_path = images_train / 'Open_Eyes'
    if open_eyes_path.exists():
        for img_file in open_eyes_path.glob('*.*'):
            if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                all_images.append((img_file, 0, 'awake'))   # class 0 = awake
    
    print(f"✅ Found {len(all_images)} images")
    
    if len(all_images) == 0:
        print("❌ No images found!")
        return
    
    # Split into train and val
    train_images, val_images = train_test_split(all_images, test_size=0.2, random_state=42)
    
    print(f"📊 Train: {len(train_images)} | Val: {len(val_images)}\n")
    
    # Ensure val folders exist
    images_val = dataset_path / 'images' / 'val'
    images_val.mkdir(parents=True, exist_ok=True)
    labels_val.mkdir(parents=True, exist_ok=True)
    
    # Process training images
    print("📁 Creating training images and labels...")
    for idx, (img_path, class_id, class_name) in enumerate(train_images):
        if (idx + 1) % max(1, len(train_images) // 10) == 0:
            print(f"   {idx + 1}/{len(train_images)} ✓")
        
        try:
            # Move image (rename to remove from subfolder)
            dest_img = images_train / img_path.name
            if img_path != dest_img:  # Only move if in subfolder
                shutil.move(str(img_path), str(dest_img))
            
            # Create YOLO label
            label_path = labels_train / img_path.stem
            
            with open(f"{label_path}.txt", 'w') as f:
                # class_id center_x center_y width height (normalized)
                f.write(f"{class_id} 0.5 0.5 0.9 0.9\n")
        
        except Exception as e:
            print(f"⚠️  Error: {e}")
    
    # Process validation images
    print("📁 Creating validation images and labels...")
    for idx, (img_path, class_id, class_name) in enumerate(val_images):
        if (idx + 1) % max(1, len(val_images) // 10) == 0:
            print(f"   {idx + 1}/{len(val_images)} ✓")
        
        try:
            # Copy to val folder
            dest_img = images_val / img_path.name
            shutil.copy2(str(img_path), str(dest_img))
            
            # Create YOLO label
            label_path = labels_val / img_path.stem
            
            with open(f"{label_path}.txt", 'w') as f:
                f.write(f"{class_id} 0.5 0.5 0.9 0.9\n")
        
        except Exception as e:
            print(f"⚠️  Error: {e}")
    
    # Remove empty class folders
    if closed_eyes_path.exists():
        shutil.rmtree(closed_eyes_path)
    if open_eyes_path.exists():
        shutil.rmtree(open_eyes_path)
    
    print("\n" + "="*60)
    print("✅ Dataset fixed!")
    print("="*60)
    
    # Verify
    train_images_count = len(list((images_train).glob('*.*')))
    val_images_count = len(list((images_val).glob('*.*')))
    train_labels_count = len(list((labels_train).glob('*.txt')))
    val_labels_count = len(list((labels_val).glob('*.txt')))
    
    print(f"\n📊 Final Structure:")
    print(f"   Training: {train_images_count} images, {train_labels_count} labels")
    print(f"   Validation: {val_images_count} images, {val_labels_count} labels")
    print(f"   Total: {train_images_count + val_images_count} images")
    
    if train_labels_count == train_images_count and val_labels_count == val_images_count:
        print(f"\n✅ Ready to train!")
    else:
        print(f"\n⚠️  Labels don't match images!")

if __name__ == '__main__':
    fix_dataset()
