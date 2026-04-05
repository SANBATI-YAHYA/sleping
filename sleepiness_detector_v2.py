#!/usr/bin/env python3
"""
Advanced Real-time Sleepiness Detection System
- MediaPipe Face Detection (single face processing)
- YOLOv8 Eye State Classification
- Offline Voice Alerts (pyttsx3)
- Real-time performance with smoothing
"""

import cv2
import numpy as np
from pathlib import Path
import argparse
import time
import threading
from collections import deque
import logging

try:
    import mediapipe as mp
except ImportError:
    print("ERROR: mediapipe not installed. Install with: pip install mediapipe")
    exit(1)

try:
    import pyttsx3
except ImportError:
    print("ERROR: pyttsx3 not installed. Install with: pip install pyttsx3")
    exit(1)

from ultralytics import YOLO

logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(name)s: %(message)s')
logger = logging.getLogger(__name__)


class AdvancedSleepinessDetector:
    """
    Advanced detector using MediaPipe for face detection and YOLOv8 for eye state.
    Processes only the largest face per frame.
    """
    
    def __init__(
        self,
        model_path,
        confidence_threshold=0.7,
        voice_alert=True,
        alert_delay=3.0,
        smoothing_frames=3,
        min_detection_confidence=0.5,
    ):
        """
        Initialize the advanced sleepiness detector.
        
        Args:
            model_path: Path to trained YOLOv8 model
            confidence_threshold: Confidence threshold for asleep classification
            voice_alert: Enable voice alerts
            alert_delay: Delay between alerts (seconds)
            smoothing_frames: Frames to smooth detection (e.g., 3 means alert after 3 consecutive asleep frames)
            min_detection_confidence: MediaPipe face detection confidence
        """
        self.model_path = Path(model_path)
        self.confidence_threshold = confidence_threshold
        self.voice_alert = voice_alert
        self.alert_delay = alert_delay
        self.smoothing_frames = smoothing_frames
        self.min_detection_confidence = min_detection_confidence
        
        # Load YOLOv8 model
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        logger.info(f"📦 Loading YOLOv8 model: {self.model_path}")
        self.yolo_model = YOLO(str(self.model_path))
        
        # Initialize MediaPipe Face Detection
        logger.info("👤 Initializing MediaPipe Face Detection")
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detector = self.mp_face_detection.FaceDetection(
            model_selection=1,  # 1 for full-range (handles far faces), 0 for short-range
            min_detection_confidence=self.min_detection_confidence
        )
        
        # Initialize TTS engine
        self.tts_engine = None
        if self.voice_alert:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)
                self.tts_engine.setProperty('volume', 1.0)
                logger.info("🔊 Voice alerts enabled")
            except Exception as e:
                logger.warning(f"TTS unavailable ({e}). Voice alerts disabled.")
                self.voice_alert = False
        
        # State tracking
        self.last_alert_time = time.time()
        self.asleep_frame_buffer = deque(maxlen=smoothing_frames)
        self.fps = 0
        self.frame_times = deque(maxlen=30)
        
        # Statistics
        self.stats = {
            'total_frames': 0,
            'faces_detected': 0,
            'awake_frames': 0,
            'asleep_frames': 0,
            'alerts_triggered': 0,
            'start_time': time.time()
        }
    
    def get_largest_face(self, detections, frame_height, frame_width):
        """
        Extract the largest face (closest to camera) from multiple detections.
        
        Args:
            detections: MediaPipe face detections
            frame_height: Height of frame
            frame_width: Width of frame
            
        Returns:
            Largest face bounding box (x_min, y_min, x_max, y_max) or None
        """
        if not detections or not detections.detections:
            return None
        
        largest_face = None
        largest_area = 0
        
        for detection in detections.detections:
            bbox = detection.location_data.relative_bounding_box
            
            # Convert normalized coordinates to pixel values
            x_min = int(bbox.xmin * frame_width)
            y_min = int(bbox.ymin * frame_height)
            x_max = int((bbox.xmin + bbox.width) * frame_width)
            y_max = int((bbox.ymin + bbox.height) * frame_height)
            
            # Clamp to frame boundaries
            x_min = max(0, x_min)
            y_min = max(0, y_min)
            x_max = min(frame_width, x_max)
            y_max = min(frame_height, y_max)
            
            # Calculate area
            area = (x_max - x_min) * (y_max - y_min)
            
            if area > largest_area:
                largest_area = area
                largest_face = (x_min, y_min, x_max, y_max)
        
        return largest_face
    
    def preprocess_face(self, frame, face_box, target_size=640):
        """
        Crop and preprocess face region for YOLOv8.
        
        Args:
            frame: Input frame
            face_box: Bounding box (x_min, y_min, x_max, y_max)
            target_size: Target size for YOLOv8 input
            
        Returns:
            Cropped and resized face image
        """
        x_min, y_min, x_max, y_max = face_box
        face_roi = frame[y_min:y_max, x_min:x_max]
        
        # Resize to match YOLOv8 input size
        face_resized = cv2.resize(face_roi, (target_size, target_size))
        
        return face_resized, face_roi
    
    def extract_and_crop_eyes(self, face_roi, face_box):
        """
        Extract eye regions from the face ROI.
        Assumes top half of face contains eyes.
        
        Args:
            face_roi: Cropped face region
            face_box: Original face bounding box
            
        Returns:
            Cropped eyes region (top half of face)
        """
        height, width = face_roi.shape[:2]
        # Eyes are typically in upper 40% of face
        eye_region = face_roi[:int(height * 0.4), :]
        return eye_region
    
    def speak_async(self, text):
        """Trigger voice alert in separate thread."""
        if not self.voice_alert or self.tts_engine is None:
            return
        
        def speak():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                logger.error(f"TTS Error: {e}")
        
        thread = threading.Thread(target=speak, daemon=True)
        thread.start()
    
    def trigger_alert(self):
        """Trigger sleepiness alert with rate limiting."""
        current_time = time.time()
        
        if current_time - self.last_alert_time < self.alert_delay:
            return
        
        self.last_alert_time = current_time
        self.stats['alerts_triggered'] += 1
        
        alert_text = "Rak fiii9"  # Arabic: "Wake up!"
        logger.warning(f"🚨 ALERT #{self.stats['alerts_triggered']}: {alert_text}")
        self.speak_async(alert_text)
    
    def extract_and_crop_eyes(self, face_roi, face_box):
        """
        Extract eye regions from the face ROI.
        Assumes top half of face contains eyes.
        
        Args:
            face_roi: Cropped face region
            face_box: Original face bounding box
            
        Returns:
            Cropped eyes region (top half of face)
        """
        height, width = face_roi.shape[:2]
        # Eyes are typically in upper 40% of face
        eye_region = face_roi[:int(height * 0.4), :]
        return eye_region
    
    def process_frame(self, frame):
        """
        Process single frame: detect face → crop → detect eyes → classify with YOLOv8.
        
        Args:
            frame: Input frame from webcam
            
        Returns:
            Annotated frame, detection results
        """
        current_time = time.time()
        self.frame_times.append(current_time)
        self.stats['total_frames'] += 1
        
        frame_height, frame_width = frame.shape[:2]
        result_dict = {
            'face_detected': False,
            'state': 'unknown',
            'confidence': 0.0,
            'face_box': None,
            'eyes_detected': False
        }
        
        # Convert to RGB for MediaPipe
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces with MediaPipe
        detections = self.face_detector.process(frame_rgb)
        
        # Get largest face (prioritize closest)
        face_box = self.get_largest_face(detections, frame_height, frame_width)
        
        if face_box is None:
            # No face detected
            self.asleep_frame_buffer.append(False)
            status_text = "⚠️ No Face Detected"
            cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 255), 2)
            return frame, result_dict
        
        # Face detected
        result_dict['face_detected'] = True
        self.stats['faces_detected'] += 1
        
        x_min, y_min, x_max, y_max = face_box
        
        # Preprocess face for YOLOv8
        face_resized, face_roi = self.preprocess_face(frame, face_box)
        
        # Extract eye region from face
        eyes_roi = self.extract_and_crop_eyes(face_roi, face_box)
        
        # Run YOLOv8 inference on full face
        yolo_results = self.yolo_model(face_resized, conf=0.3, verbose=False)
        
        is_asleep = False
        
        # Process YOLOv8 detections
        if len(yolo_results) > 0 and yolo_results[0].boxes is not None:
            result = yolo_results[0]
            boxes = result.boxes
            
            if len(boxes) > 0:
                # Take the first (largest) detection
                box = boxes[0]
                confidence = float(box.conf[0].cpu().numpy())
                class_id = int(box.cls[0].cpu().numpy())
                class_name = self.yolo_model.names[class_id]
                
                result_dict['state'] = class_name
                result_dict['confidence'] = confidence
                result_dict['eyes_detected'] = True
                
                # Determine if asleep (with confidence threshold)
                if class_name == 'asleep' and confidence > self.confidence_threshold:
                    is_asleep = True
                    self.stats['asleep_frames'] += 1
                else:
                    self.stats['awake_frames'] += 1
                
                # Draw bounding box on original face region
                color = (0, 0, 255) if is_asleep else (0, 255, 0)  # Red for asleep, Green for awake
                thickness = 3 if is_asleep else 2
                cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), color, thickness)
                
                # Draw label with confidence
                label = f"{class_name.upper()}: {confidence:.2f}"
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(frame, (x_min, y_min - 30), (x_min + label_size[0] + 10, y_min), color, -1)
                cv2.putText(frame, label, (x_min + 5, y_min - 8), cv2.FONT_HERSHEY_SIMPLEX, 
                           0.6, (255, 255, 255), 2)
                
                # Draw eyes region outline on original frame (top 40% of face)
                eyes_height = int((y_max - y_min) * 0.4)
                eye_box_color = (255, 165, 0)  # Orange for eye region
                cv2.rectangle(frame, (x_min, y_min), (x_max, y_min + eyes_height), eye_box_color, 1)
                cv2.putText(frame, "EYES", (x_min + 5, y_min + 15), cv2.FONT_HERSHEY_SIMPLEX, 
                           0.5, eye_box_color, 1)
        else:
            self.stats['awake_frames'] += 1
        
        # Smoothing: track consecutive asleep frames
        self.asleep_frame_buffer.append(is_asleep)
        
        # Trigger alert if enough consecutive asleep frames
        consecutive_asleep = sum(self.asleep_frame_buffer)
        if consecutive_asleep >= self.smoothing_frames:
            self.trigger_alert()
        
        # Display status on frame
        status_text = "🔴 ASLEEP!" if is_asleep else "🟢 AWAKE"
        status_color = (0, 0, 255) if is_asleep else (0, 255, 0)
        cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
        
        # Display FPS
        if len(self.frame_times) >= 2:
            self.fps = len(self.frame_times) / (self.frame_times[-1] - self.frame_times[0])
        
        fps_text = f"FPS: {self.fps:.1f}"
        cv2.putText(frame, fps_text, (frame_width - 180, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.6, (0, 255, 0), 2)
        
        # Display statistics at bottom
        awake_pct = (self.stats['awake_frames'] / max(1, self.stats['total_frames'])) * 100
        stats_text = f"Faces: {self.stats['faces_detected']} | Awake: {awake_pct:.1f}% | Alerts: {self.stats['alerts_triggered']}"
        cv2.putText(frame, stats_text, (10, frame_height - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.5, (200, 200, 200), 1)
        
        # Display eye region info
        eye_info = "Eyes: DETECTED" if result_dict['eyes_detected'] else "Eyes: NOT DETECTED"
        eye_info_color = (0, 255, 0) if result_dict['eyes_detected'] else (0, 165, 255)
        cv2.putText(frame, eye_info, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, eye_info_color, 1)
        
        return frame, result_dict
    
    def run(self, source=0, auto_camera=False, max_cameras=5):
        """
        Run real-time sleepiness detection.
        
        Args:
            source: Camera index (int), video file path, or stream URL
            auto_camera: Auto-detect first working webcam
            max_cameras: Max camera indices to scan
        """
        logger.info("📹 Starting Advanced Real-time Detection")
        logger.info("Controls: Q=Quit | S=Toggle Voice | R=Reset Stats")
        
        # Resolve source
        source_to_open = source
        if auto_camera:
            source_to_open = self._find_available_camera(max_cameras)
            if source_to_open is None:
                logger.error(f"❌ No working camera found in indices 0..{max_cameras - 1}")
                return
        
        cap = cv2.VideoCapture(source_to_open)
        
        if not cap.isOpened():
            logger.error(f"❌ Failed to open source: {source_to_open}")
            return
        
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        logger.info(f"📷 Input resolution: {frame_width}x{frame_height}")
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    logger.warning("⚠️ Failed to read frame")
                    break
                
                # Process frame
                frame, _ = self.process_frame(frame)
                
                # Display
                cv2.imshow('Advanced Sleepiness Detection', frame)
                
                # Keyboard controls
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
                        'faces_detected': 0,
                        'awake_frames': 0,
                        'asleep_frames': 0,
                        'alerts_triggered': 0,
                        'start_time': time.time()
                    }
                    self.asleep_frame_buffer.clear()
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            self.print_stats()
    
    def _find_available_camera(self, max_cameras=5):
        """Find first available camera index."""
        for idx in range(max_cameras):
            cap = cv2.VideoCapture(idx)
            if cap.isOpened():
                ret, _ = cap.read()
                cap.release()
                if ret:
                    logger.info(f"✅ Camera found at index: {idx}")
                    return idx
        return None
    
    def print_stats(self):
        """Print final statistics."""
        elapsed_time = time.time() - self.stats['start_time']
        
        logger.info("\n" + "=" * 70)
        logger.info("📊 FINAL STATISTICS")
        logger.info("=" * 70)
        logger.info(f"Total frames processed: {self.stats['total_frames']}")
        logger.info(f"Duration: {elapsed_time:.1f} seconds")
        logger.info(f"Average FPS: {self.stats['total_frames'] / (elapsed_time + 1e-6):.1f}")
        logger.info(f"Faces detected: {self.stats['faces_detected']}")
        logger.info(f"Awake frames: {self.stats['awake_frames']} ({self.stats['awake_frames'] / max(1, self.stats['total_frames']) * 100:.1f}%)")
        logger.info(f"Asleep frames: {self.stats['asleep_frames']} ({self.stats['asleep_frames'] / max(1, self.stats['total_frames']) * 100:.1f}%)")
        logger.info(f"Total alerts triggered: {self.stats['alerts_triggered']}")
        logger.info("=" * 70 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Advanced Real-time Sleepiness Detection with MediaPipe + YOLOv8'
    )
    parser.add_argument(
        '--model',
        type=str,
        default='best.pt',
        help='Path to trained YOLOv8 model'
    )
    parser.add_argument(
        '--source',
        type=str,
        default='0',
        help='Input source: camera index, video file, or URL'
    )
    parser.add_argument(
        '--auto-camera',
        action='store_true',
        help='Auto-detect first working webcam'
    )
    parser.add_argument(
        '--max-cameras',
        type=int,
        default=5,
        help='Max camera indices to scan'
    )
    parser.add_argument(
        '--confidence',
        type=float,
        default=0.7,
        help='Confidence threshold for asleep classification (default: 0.7)'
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
        '--smoothing',
        type=int,
        default=3,
        help='Consecutive frames for smoothing detection (default: 3)'
    )
    parser.add_argument(
        '--face-confidence',
        type=float,
        default=0.5,
        help='MediaPipe face detection confidence (default: 0.5)'
    )
    
    args = parser.parse_args()
    
    # Parse source
    source = args.source
    auto_camera = args.auto_camera
    
    if source.isdigit():
        source = int(source)
    
    try:
        detector = AdvancedSleepinessDetector(
            model_path=args.model,
            confidence_threshold=args.confidence,
            voice_alert=not args.no_alert,
            alert_delay=args.alert_delay,
            smoothing_frames=args.smoothing,
            min_detection_confidence=args.face_confidence,
        )
        detector.run(source=source, auto_camera=auto_camera, max_cameras=args.max_cameras)
    
    except FileNotFoundError as e:
        logger.error(f"❌ {e}")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
