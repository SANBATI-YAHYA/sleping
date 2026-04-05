#!/usr/bin/env python3
"""
Real-time YOLOv8 Sleepiness Detection with Voice Alerts
Detects awake vs asleep states and provides audio warnings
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

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def list_available_cameras(max_cameras=5):
    """Return a list of camera indices that can be opened and read."""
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
        print_result=False,
        result_interval=1.0,
    ):
        """
        Initialize sleepiness detector.
        
        Args:
            model_path: Path to trained YOLOv8 model
            confidence: Confidence threshold for detection
            voice_alert: Enable voice alerts
            alert_delay: Delay in seconds before triggering alert again
        """
        self.model_path = Path(model_path)
        self.confidence = confidence
        self.voice_alert = voice_alert
        self.alert_delay = alert_delay
        self.print_result = print_result
        self.result_interval = result_interval
        
        # Load model
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        logger.info(f"📦 Loading model: {self.model_path}")
        self.model = YOLO(str(self.model_path))
        
        # Initialize TTS engine only when voice alerts are enabled.
        self.tts_engine = None
        if self.voice_alert:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)  # Speech rate
                self.tts_engine.setProperty('volume', 1.0)  # Volume
            except Exception as e:
                logger.warning(f"TTS unavailable ({e}). Voice alerts disabled.")
                self.voice_alert = False
        
        # Variables for alert management
        self.last_alert_time = time.time()
        self.asleep_frame_count = 0
        self.asleep_threshold = 10  # Trigger alert after 10 consecutive asleep frames
        
        # Frame rate tracking
        self.fps = 0
        self.frame_times = deque(maxlen=30)
        self.last_result_log_time = 0.0
        
        # Statistics
        self.stats = {
            'total_frames': 0,
            'awake_frames': 0,
            'asleep_frames': 0,
            'alerts_triggered': 0,
            'start_time': time.time()
        }
    
    def speak(self, text):
        """Trigger voice alert in separate thread."""
        if not self.voice_alert:
            return
        
        def speak_async():
            try:
                if self.tts_engine is None:
                    return
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                logger.error(f"TTS Error: {e}")
        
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
        
        alert_text = "Rak fiii9"  # Arabic text for "Wake up!"
        
        logger.warning(f"🚨 ALERT #{self.stats['alerts_triggered']}: {alert_text}")
        self.speak(alert_text)
    
    def process_frame(self, frame):
        """
        Process single frame for sleepiness detection.
        
        Args:
            frame: Input frame from webcam
            
        Returns:
            frame: Annotated frame
            is_sleepy: Boolean indicating if person appears sleepy
        """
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

        # Optional terminal output useful for streams/headless runs.
        if self.print_result and (current_time - self.last_result_log_time >= self.result_interval):
            state = "ASLEEP" if is_sleepy else "AWAKE"
            logger.info(f"Result: {state} | FPS: {self.fps:.1f} | Alerts: {self.stats['alerts_triggered']}")
            self.last_result_log_time = current_time
        
        return frame, is_sleepy
    
    def run(self, source=0, auto_camera=False, max_cameras=5):
        """
        Run real-time sleepiness detection.
        
        Args:
            source: Camera index, video path, or stream URL
            auto_camera: Auto-find first working webcam index
            max_cameras: Max camera indices to scan when auto mode is enabled
        """
        logger.info("📹 Starting Real-time Detection")
        logger.info("Press 'q' to quit, 's' to toggle sound, 'r' to reset stats")

        # Resolve input source: camera index, local file, or stream URL.
        source_to_open = source
        if auto_camera:
            cameras = list_available_cameras(max_cameras=max_cameras)
            if not cameras:
                logger.error(f"❌ No working camera found in indices 0..{max_cameras - 1}")
                return
            source_to_open = cameras[0]
            logger.info(f"✅ Auto camera selected: {source_to_open}")
        elif isinstance(source, str) and source.isdigit():
            source_to_open = int(source)

        if isinstance(source_to_open, str):
            source_l = source_to_open.lower()
            is_url = source_l.startswith(('rtsp://', 'rtmp://', 'http://', 'https://'))
            is_file = Path(source_to_open).exists()
            if not is_url and not is_file:
                logger.error(f"❌ Source not found: {source_to_open}")
                return

        cap = cv2.VideoCapture(source_to_open)
        
        if not cap.isOpened():
            logger.error(f"❌ Failed to open source: {source_to_open}")
            return
        
        # Get camera properties
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        logger.info(f"📷 Input resolution: {frame_width}x{frame_height}")
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    logger.warning("⚠️  Failed to read frame")
                    break
                
                # Process frame
                frame, is_sleepy = self.process_frame(frame)
                
                # Display frame
                cv2.imshow('YOLOv8 Sleepiness Detection', frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    logger.info("🛑 Stopping detection...")
                    break
                elif key == ord('s'):
                    self.voice_alert = not self.voice_alert
                    status = "enabled" if self.voice_alert else "disabled"
                    logger.info(f"🔊 Voice alerts {status}")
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
        logger.info("📊 Final Statistics")
        logger.info("=" * 60)
        logger.info(f"Total frames processed: {self.stats['total_frames']}")
        logger.info(f"Duration: {elapsed_time:.1f} seconds")
        logger.info(f"Average FPS: {self.stats['total_frames'] / (elapsed_time + 1e-6):.1f}")
        logger.info(f"Awake frames: {self.stats['awake_frames']} ({self.stats['awake_frames'] / max(1, self.stats['total_frames']) * 100:.1f}%)")
        logger.info(f"Asleep frames: {self.stats['asleep_frames']} ({self.stats['asleep_frames'] / max(1, self.stats['total_frames']) * 100:.1f}%)")
        logger.info(f"Total alerts triggered: {self.stats['alerts_triggered']}")
        logger.info("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Real-time sleepiness detection with YOLOv8'
    )
    parser.add_argument(
        '--model',
        type=str,
        default='runs/detect/sleepiness_detection/weights/best.pt',
        help='Path to trained model (default: runs/detect/sleepiness_detection/weights/best.pt)'
    )
    parser.add_argument(
        '--confidence',
        type=float,
        default=0.5,
        help='Confidence threshold (default: 0.5)'
    )
    parser.add_argument(
        '--camera',
        type=int,
        default=0,
        help='Camera ID (default: 0, kept for backward compatibility)'
    )
    parser.add_argument(
        '--source',
        type=str,
        default=None,
        help='Input source: camera index ("0"), video file (.mp4), or stream URL (rtsp/http)'
    )
    parser.add_argument(
        '--auto-camera',
        action='store_true',
        help='Auto-detect first working webcam index (0,1,2,...)'
    )
    parser.add_argument(
        '--max-cameras',
        type=int,
        default=5,
        help='Maximum webcam indices to scan with --auto-camera (default: 5)'
    )
    parser.add_argument(
        '--no-alert',
        action='store_true',
        help='Disable voice alerts'
    )
    parser.add_argument(
        '--alert-delay',
        type=float,
        default=3.0,
        help='Delay between alerts in seconds (default: 3.0)'
    )
    parser.add_argument(
        '--print-result',
        action='store_true',
        help='Print detection result periodically in terminal (useful for streams/headless)'
    )
    parser.add_argument(
        '--result-interval',
        type=float,
        default=1.0,
        help='Seconds between terminal result logs when --print-result is used (default: 1.0)'
    )
    
    args = parser.parse_args()

    source = args.source if args.source is not None else args.camera
    auto_camera = args.auto_camera or (isinstance(source, str) and source.lower() == 'auto')
    if isinstance(source, str) and source.lower() == 'auto':
        source = 0
    
    try:
        detector = SleepinessDetector(
            model_path=args.model,
            confidence=args.confidence,
            voice_alert=not args.no_alert,
            alert_delay=args.alert_delay,
            print_result=args.print_result,
            result_interval=args.result_interval,
        )
        detector.run(source=source, auto_camera=auto_camera, max_cameras=args.max_cameras)
    
    except FileNotFoundError as e:
        logger.error(f"❌ {e}")
        logger.info("Train a model first using: python scripts/train.py")
    except Exception as e:
        logger.error(f"❌ Error: {e}")


if __name__ == '__main__':
    main()
