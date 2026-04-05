#!/usr/bin/env python3
"""
🎥 Real-time Sleepiness Detection with Webcam & Voice Alerts
Test your YOLOv8 model on your face in real-time

Usage:
    python test_with_webcam.py --model best.pt --camera 0
    python test_with_webcam.py --model best.pt --camera 0 --alert-delay 2.0 --confidence 0.6
"""

import cv2
import numpy as np
from pathlib import Path
import argparse
import time
import threading
from collections import deque
import pyttsx3
from ultralytics import YOLO
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


def list_available_cameras(max_cameras=5):
    """Find available webcams."""
    available = []
    for idx in range(max_cameras):
        cap = cv2.VideoCapture(idx)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                available.append(idx)
            cap.release()
    return available


class SleepinessDetector:
    def __init__(
        self,
        model_path,
        confidence=0.5,
        voice_alert=True,
        alert_delay=3.0,
    ):
        """Initialize sleepiness detector."""
        self.model_path = Path(model_path)
        self.confidence = confidence
        self.voice_alert = voice_alert
        self.alert_delay = alert_delay
        
        if not self.model_path.exists():
            raise FileNotFoundError(f"❌ Model not found: {model_path}")
        
        logger.info(f"📦 Loading model: {self.model_path}")
        self.model = YOLO(str(self.model_path))
        
        # Initialize TTS engine for voice alerts
        self.tts_engine = None
        if self.voice_alert:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)  # Speech rate
                self.tts_engine.setProperty('volume', 1.0)  # Volume
                logger.info("🔊 Voice alerts enabled")
            except Exception as e:
                logger.warning(f"⚠️  TTS unavailable ({e}). Voice alerts disabled.")
                self.voice_alert = False
        
        # Variables for alert management
        self.last_alert_time = time.time()
        self.asleep_frame_count = 0
        self.asleep_threshold = 10  # Trigger alert after 10 consecutive asleep frames
        
        # Frame rate tracking
        self.fps = 0
        self.frame_times = deque(maxlen=30)
        
        # Statistics
        self.stats = {
            'total_frames': 0,
            'awake_frames': 0,
            'asleep_frames': 0,
            'alerts_triggered': 0,
            'start_time': time.time()
        }
    
    def speak(self, text):
        """Trigger voice alert in separate thread (non-blocking)."""
        if not self.voice_alert:
            return
        
        def speak_async():
            try:
                if self.tts_engine is None:
                    return
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                logger.error(f"🔴 TTS Error: {e}")
        
        thread = threading.Thread(target=speak_async, daemon=True)
        thread.start()
    
    def trigger_alert(self):
        """Trigger sleepiness alert with voice notification."""
        current_time = time.time()
        
        # Check if enough time has passed since last alert
        if current_time - self.last_alert_time < self.alert_delay:
            return
        
        self.last_alert_time = current_time
        self.stats['alerts_triggered'] += 1
        
        alert_text = "Wake up!"  # Your alert message
        
        logger.warning(f"🚨 ALERT #{self.stats['alerts_triggered']}: {alert_text}")
        self.speak(alert_text)
    
    def process_frame(self, frame):
        """Process single frame for sleepiness detection."""
        # Record frame time for FPS calculation
        current_time = time.time()
        self.frame_times.append(current_time)
        
        # Update statistics
        self.stats['total_frames'] += 1
        
        # Run inference
        results = self.model(frame, conf=self.confidence, verbose=False)
        
        is_sleepy = False
        
        # Process detections
        if len(results) > 0 and results[0].boxes is not None:
            result = results[0]
            boxes = result.boxes
            
            for box in boxes:
                # Get box coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = box.conf[0].cpu().numpy()
                class_id = int(box.cls[0].cpu().numpy())
                
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                
                # Get class name
                class_name = self.model.names[class_id]
                
                # Determine color and status
                if class_name == 'awake':
                    color = (0, 255, 0)  # Green for awake
                    self.asleep_frame_count = 0
                else:  # asleep
                    color = (0, 0, 255)  # Red for asleep
                    is_sleepy = True
                    self.asleep_frame_count += 1
                
                # Draw bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                
                # Draw label with confidence
                label = f"{class_name}: {confidence:.2f}"
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(frame, (x1, y1 - 25), (x1 + label_size[0], y1), color, -1)
                cv2.putText(frame, label, (x1, y1 - 7), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Update statistics
        if is_sleepy:
            self.stats['asleep_frames'] += 1
        else:
            self.stats['awake_frames'] += 1
        
        # Trigger alert if threshold reached
        if self.asleep_frame_count >= self.asleep_threshold:
            self.trigger_alert()
        
        # Calculate and display FPS
        if len(self.frame_times) >= 2:
            fps = len(self.frame_times) / (self.frame_times[-1] - self.frame_times[0])
            self.fps = fps
        
        # Display status and FPS on frame
        status_text = "🔴 ASLEEP!" if is_sleepy else "🟢 AWAKE"
        status_color = (0, 0, 255) if is_sleepy else (0, 255, 0)
        cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        fps_text = f"FPS: {self.fps:.1f}"
        cv2.putText(frame, fps_text, (frame.shape[1] - 150, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Display statistics
        awake_pct = (self.stats['awake_frames'] / max(1, self.stats['total_frames'])) * 100
        stats_text = f"Awake: {awake_pct:.1f}% | Alerts: {self.stats['alerts_triggered']}"
        cv2.putText(frame, stats_text, (10, frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        return frame, is_sleepy
    
    def run(self, camera_index=0, auto_camera=False, max_cameras=5):
        """Run real-time sleepiness detection on webcam."""
        logger.info("=" * 60)
        logger.info("🎥 SLEEPINESS DETECTION WITH WEBCAM")
        logger.info("=" * 60)
        logger.info("Press 'q' to quit")
        logger.info("Press 's' to toggle voice alerts ON/OFF")
        logger.info("Press 'r' to reset statistics")
        logger.info("=" * 60 + "\n")

        # Auto-detect camera if requested
        source_to_open = camera_index
        if auto_camera:
            cameras = list_available_cameras(max_cameras=max_cameras)
            if not cameras:
                logger.error(f"❌ No working camera found in indices 0..{max_cameras - 1}")
                return
            source_to_open = cameras[0]
            logger.info(f"✅ Auto-detected camera: index {source_to_open}\n")

        cap = cv2.VideoCapture(source_to_open)
        
        if not cap.isOpened():
            logger.error(f"❌ Failed to open camera {source_to_open}")
            logger.info("💡 Try: --camera 0 or --camera 1 or use --auto-camera")
            return
        
        # Get camera properties
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        logger.info(f"📷 Camera resolution: {frame_width}x{frame_height}")
        logger.info(f"⚙️  Confidence threshold: {self.confidence}")
        logger.info(f"⏱️  Alert delay: {self.alert_delay}s\n")
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    logger.warning("⚠️  Failed to read frame")
                    break
                
                # Process frame
                frame, is_sleepy = self.process_frame(frame)
                
                # Display frame
                cv2.imshow('🎥 Sleepiness Detection - Press Q to Quit', frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    logger.info("\n🛑 Stopping detection...")
                    break
                elif key == ord('s'):
                    self.voice_alert = not self.voice_alert
                    status = "🔊 ENABLED" if self.voice_alert else "🔇 DISABLED"
                    logger.info(f"Voice alerts {status}")
                elif key == ord('r'):
                    logger.info("🔄 Resetting statistics...")
                    self.stats = {
                        'total_frames': 0,
                        'awake_frames': 0,
                        'asleep_frames': 0,
                        'alerts_triggered': 0,
                        'start_time': time.time()
                    }
                    self.asleep_frame_count = 0
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            
            # Print final statistics
            self.print_stats()
    
    def print_stats(self):
        """Print final statistics."""
        elapsed_time = time.time() - self.stats['start_time']
        
        logger.info("\n" + "=" * 60)
        logger.info("📊 FINAL STATISTICS")
        logger.info("=" * 60)
        logger.info(f"Total frames:        {self.stats['total_frames']}")
        logger.info(f"Duration:            {elapsed_time:.1f}s")
        logger.info(f"Average FPS:         {self.stats['total_frames'] / (elapsed_time + 1e-6):.1f}")
        logger.info(f"")
        logger.info(f"Awake frames:        {self.stats['awake_frames']} ({self.stats['awake_frames'] / max(1, self.stats['total_frames']) * 100:.1f}%)")
        logger.info(f"Asleep frames:       {self.stats['asleep_frames']} ({self.stats['asleep_frames'] / max(1, self.stats['total_frames']) * 100:.1f}%)")
        logger.info(f"")
        logger.info(f"Total alerts:        {self.stats['alerts_triggered']}")
        logger.info("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='🎥 Real-time Sleepiness Detection with Webcam & Voice Alerts',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_with_webcam.py --model best.pt --camera 0
  python test_with_webcam.py --model best.pt --auto-camera
  python test_with_webcam.py --model best.pt --camera 0 --confidence 0.7 --alert-delay 2.0
  python test_with_webcam.py --model best.pt --camera 0 --no-alert
        """
    )
    
    parser.add_argument(
        '--model',
        type=str,
        required=True,
        help='Path to trained YOLOv8 model (best.pt)'
    )
    parser.add_argument(
        '--camera',
        type=int,
        default=0,
        help='Camera index (default: 0, try 1,2,3 if not working)'
    )
    parser.add_argument(
        '--auto-camera',
        action='store_true',
        help='Auto-detect first working camera'
    )
    parser.add_argument(
        '--max-cameras',
        type=int,
        default=5,
        help='Max camera indices to scan with --auto-camera'
    )
    parser.add_argument(
        '--confidence',
        type=float,
        default=0.5,
        help='Detection confidence threshold (0.0-1.0, default: 0.5)'
    )
    parser.add_argument(
        '--alert-delay',
        type=float,
        default=3.0,
        help='Delay between voice alerts in seconds (default: 3.0)'
    )
    parser.add_argument(
        '--no-alert',
        action='store_true',
        help='Disable voice alerts (testing only)'
    )
    
    args = parser.parse_args()

    try:
        detector = SleepinessDetector(
            model_path=args.model,
            confidence=args.confidence,
            voice_alert=not args.no_alert,
            alert_delay=args.alert_delay,
        )
        detector.run(
            camera_index=args.camera,
            auto_camera=args.auto_camera,
            max_cameras=args.max_cameras
        )
    
    except FileNotFoundError as e:
        logger.error(f"❌ {e}")
    except Exception as e:
        logger.error(f"❌ Error: {e}")


if __name__ == '__main__':
    main()
