import cv2
import numpy as np
from typing import Dict, Any, List
import json

class VideoAnalytics:
    def __init__(self):
        # Initialize face detection
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Initialize background subtractor for motion detection
        self.background_subtractor = cv2.createBackgroundSubtractorMOG2()
        
        # For object detection (using OpenCV's DNN)
        self.net = None
        self.classes = []
        self._init_object_detection()
    
    def _init_object_detection(self):
        """Initialize object detection model"""
        try:
            # Load COCO class names
            with open('common/coco.names', 'r') as f:
                self.classes = [line.strip() for line in f.readlines()]
            
            # Load YOLO model (you would need to download these files)
            # self.net = cv2.dnn.readNet('yolov3.weights', 'yolov3.cfg')
            print("Object detection initialized (placeholder)")
        except:
            print("Object detection model not available, using placeholder")
    
    def detect_faces(self, frame: np.ndarray) -> tuple:
        """Detect faces in frame and return annotated frame + data"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        result_frame = frame.copy()
        face_data = []
        
        for (x, y, w, h) in faces:
            # Draw rectangle around face
            cv2.rectangle(result_frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            face_data.append({
                'x': int(x), 'y': int(y), 
                'width': int(w), 'height': int(h),
                'confidence': 1.0
            })
        
        return result_frame, {
            'face_count': len(faces),
            'faces': face_data
        }
    
    def detect_objects(self, frame: np.ndarray) -> tuple:
        """Detect objects in frame (placeholder implementation)"""
        # This is a simplified version - in production you'd use a proper DNN model
        result_frame = frame.copy()
        
        # Placeholder object detection
        object_data = {
            'objects_detected': 0,
            'detections': []
        }
        
        return result_frame, object_data
    
    def analyze_motion(self, frame: np.ndarray) -> Dict[str, Any]:
        """Analyze motion in frame"""
        # Apply background subtraction
        fg_mask = self.background_subtractor.apply(frame)
        
        # Noise removal
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        motion_regions = []
        total_motion_area = 0
        
        for contour in contours:
            if cv2.contourArea(contour) > 500:  # Filter small contours
                x, y, w, h = cv2.boundingRect(contour)
                motion_regions.append({
                    'x': x, 'y': y, 'width': w, 'height': h,
                    'area': cv2.contourArea(contour)
                })
                total_motion_area += cv2.contourArea(contour)
        
        return {
            'motion_detected': len(motion_regions) > 0,
            'motion_regions': motion_regions,
            'total_motion_area': total_motion_area,
            'motion_intensity': total_motion_area / (frame.shape[0] * frame.shape[1])
        }
    
    def extract_frame_statistics(self, frame: np.ndarray) -> Dict[str, Any]:
        """Extract basic frame statistics"""
        # Convert to different color spaces
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        
        return {
            'brightness': np.mean(frame),
            'contrast': np.std(frame),
            'color_distribution': {
                'mean_bgr': frame.mean(axis=(0, 1)).tolist(),
                'mean_hsv': hsv.mean(axis=(0, 1)).tolist(),
                'mean_lab': lab.mean(axis=(0, 1)).tolist()
            },
            'sharpness': self._calculate_sharpness(frame)
        }
    
    def _calculate_sharpness(self, frame: np.ndarray) -> float:
        """Calculate image sharpness using Laplacian variance"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return cv2.Laplacian(gray, cv2.CV_64F).var()