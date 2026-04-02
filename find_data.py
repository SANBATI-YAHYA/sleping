#!/usr/bin/env python3
"""
Find where the eye images are located
"""

import os
from pathlib import Path

def find_images(start_path='.'):
    """Search for image folders"""
    print("🔍 Searching for image folders and files...\n")
    
    for root, dirs, files in os.walk(start_path):
        # Skip hidden and common non-data folders
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'runs']]
        
        # Count image files
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
        images = [f for f in files if Path(f).suffix.lower() in image_extensions]
        
        if images:
            print(f"📁 {root}")
            print(f"   └─ {len(images)} images")
            print()
    
    print("\n" + "="*60)
    print("Check the paths above to see where your data is!")

if __name__ == '__main__':
    find_images()
