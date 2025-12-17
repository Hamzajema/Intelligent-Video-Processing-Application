import cv2
import numpy as np
from typing import List, Dict, Any
import time
import os

class VideoWorker:
    def __init__(self):
        # Lazy initialization of heavy objects to avoid pickling issues
        self._face_cascade = None
        self._background_subtractor = None
        self.operation_map = {
            'grayscale': self._apply_grayscale,
            'edge_detection': self._apply_edge_detection,
            'blur': self._apply_blur,
            'face_detection': self._apply_face_detection,
            'object_detection': self._apply_object_detection,
            'motion_analysis': self._apply_motion_analysis,
            'sharpen': self._apply_sharpen,
            'sepia': self._apply_sepia
        }
    
    @property
    def face_cascade(self):
        """Lazy initialization of face cascade classifier"""
        if self._face_cascade is None:
            self._face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
        return self._face_cascade
    
    @property
    def background_subtractor(self):
        """Lazy initialization of background subtractor"""
        if self._background_subtractor is None:
            self._background_subtractor = cv2.createBackgroundSubtractorMOG2()
        return self._background_subtractor
    
    def process_chunk(self, chunk_data):
        """
        Process a chunk of frames - designed for multiprocessing
        chunk_data: tuple of (chunk, operations, chunk_id)
        """
        chunk, operations, chunk_id = chunk_data
        print(f"Worker processing chunk {chunk_id} with {len(chunk)} frames, operations: {operations}")
        
        processed_frames = []
        analytics_data = {
            'chunk_id': chunk_id,
            'frame_count': len(chunk),
            'operations': operations,
            'processing_time': 0,
            'analytics_results': []
        }
        
        start_time = time.time()
        
        for frame in chunk:
            processed_frame = frame.copy()
            frame_analytics = {}
            
            # Apply all requested operations
            for operation in operations:
                if operation in self.operation_map:
                    processed_frame, op_analytics = self.operation_map[operation](processed_frame)
                    frame_analytics.update(op_analytics)
            
            processed_frames.append(processed_frame)
            analytics_data['analytics_results'].append(frame_analytics)
        
        analytics_data['processing_time'] = time.time() - start_time
        
        return {
            'chunk_id': chunk_id,
            'processed_frames': processed_frames,
            'analytics_data': analytics_data
        }
    
    def _apply_grayscale(self, frame: np.ndarray) -> tuple:
        """Convert frame to grayscale"""
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray_frame = cv2.cvtColor(gray_frame, cv2.COLOR_GRAY2BGR)
        return gray_frame, {'grayscale_applied': True}
    
    def _apply_blur(self, frame: np.ndarray) -> tuple:
        """Apply Gaussian blur"""
        blurred = cv2.GaussianBlur(frame, (15, 15), 0)
        return blurred, {'blur_applied': True}
    
    def _apply_sharpen(self, frame: np.ndarray) -> tuple:
        """Apply sharpening filter"""
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(frame, -1, kernel)
        return sharpened, {'sharpen_applied': True}
    
    def _apply_sepia(self, frame: np.ndarray) -> tuple:
        """Apply sepia tone filter"""
        sepia_filter = np.array([[0.272, 0.534, 0.131],
                                [0.349, 0.686, 0.168],
                                [0.393, 0.769, 0.189]])
        sepia_frame = cv2.transform(frame, sepia_filter)
        sepia_frame = np.clip(sepia_frame, 0, 255)
        return sepia_frame.astype(np.uint8), {'sepia_applied': True}
    
    def _apply_face_detection(self, frame: np.ndarray) -> tuple:
        """Detect faces in frame"""
        try:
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
        except Exception as e:
            print(f"Face detection error: {e}")
            return frame, {'face_count': 0, 'faces': [], 'error': str(e)}
    
    def _apply_object_detection(self, frame: np.ndarray) -> tuple:
        """Enhanced object detection with better analytics"""
        result_frame = frame.copy()
        
        # Convert to HSV for color-based detection
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        detections = []
        
        # Detect red objects
        lower_red = np.array([0, 120, 70])
        upper_red = np.array([10, 255, 255])
        mask1 = cv2.inRange(hsv, lower_red, upper_red)
        
        lower_red = np.array([170, 120, 70])
        upper_red = np.array([180, 255, 255])
        mask2 = cv2.inRange(hsv, lower_red, upper_red)
        
        red_mask = mask1 + mask2
        
        # Detect green objects
        lower_green = np.array([40, 40, 40])
        upper_green = np.array([80, 255, 255])
        green_mask = cv2.inRange(hsv, lower_green, upper_green)
        
        # Detect blue objects
        lower_blue = np.array([100, 40, 40])
        upper_blue = np.array([140, 255, 255])
        blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)
        
        # Process red objects
        red_contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in red_contours:
            area = cv2.contourArea(contour)
            if area > 500:  # Filter small contours
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(result_frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                detections.append({
                    'type': 'red_object',
                    'x': x, 'y': y, 'width': w, 'height': h,
                    'area': area,
                    'color': 'red'
                })
        
        # Process green objects
        green_contours, _ = cv2.findContours(green_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in green_contours:
            area = cv2.contourArea(contour)
            if area > 500:
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(result_frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                detections.append({
                    'type': 'green_object',
                    'x': x, 'y': y, 'width': w, 'height': h,
                    'area': area,
                    'color': 'green'
                })
        
        # Process blue objects
        blue_contours, _ = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in blue_contours:
            area = cv2.contourArea(contour)
            if area > 500:
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(result_frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                detections.append({
                    'type': 'blue_object',
                    'x': x, 'y': y, 'width': w, 'height': h,
                    'area': area,
                    'color': 'blue'
                })
        
        return result_frame, {
            'objects_detected': len(detections),
            'detections': detections
        }

    def _apply_edge_detection(self, frame: np.ndarray) -> tuple:
        """Enhanced edge detection with analytics"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        
        # Calculate edge density (percentage of edge pixels)
        total_pixels = edges.size
        edge_pixels = np.sum(edges > 0)
        edge_density = (edge_pixels / total_pixels) * 100 if total_pixels > 0 else 0
        
        return edges_bgr, {
            'edges_detected': edge_pixels > 0,
            'edge_pixels': int(edge_pixels),
            'edge_density': edge_density,
            'total_pixels': total_pixels
        }
    
    def _apply_motion_analysis(self, frame: np.ndarray) -> tuple:
        """Analyze motion in frame and return annotated frame + data"""
        try:
            # Apply background subtraction
            fg_mask = self.background_subtractor.apply(frame)
            
            # Noise removal
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
            
            # Find contours of moving objects
            contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            motion_regions = []
            total_motion_area = 0
            result_frame = frame.copy()  # Create a copy to draw on
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 500:  # Filter small contours
                    x, y, w, h = cv2.boundingRect(contour)
                    motion_regions.append({
                        'x': x, 'y': y, 'width': w, 'height': h,
                        'area': area
                    })
                    total_motion_area += area
                    
                    # 🎨 VISUAL ANNOTATION: Draw rectangle around motion region
                    cv2.rectangle(result_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)  # Green rectangle
                    
                    # Add motion intensity indicator
                    intensity = area / (frame.shape[0] * frame.shape[1])
                    color_intensity = min(255, int(intensity * 1000))
                    cv2.putText(result_frame, f'M:{intensity:.3f}', (x, y-10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, color_intensity, 255), 1)
            
            motion_intensity = total_motion_area / (frame.shape[0] * frame.shape[1]) if frame.shape[0] * frame.shape[1] > 0 else 0
            
            # 🎨 Add motion summary to frame
            if motion_regions:
                cv2.putText(result_frame, f'Motion: {len(motion_regions)} regions', (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(result_frame, f'Intensity: {motion_intensity:.4f}', (10, 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                cv2.putText(result_frame, 'No Motion Detected', (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            return result_frame, {
                'motion_detected': len(motion_regions) > 0,
                'motion_regions': motion_regions,
                'total_motion_area': total_motion_area,
                'motion_intensity': motion_intensity
            }
            
        except Exception as e:
            print(f"Motion analysis error: {e}")
            return frame, {
                'motion_detected': False,
                'motion_regions': [],
                'total_motion_area': 0,
                'motion_intensity': 0,
                'error': str(e)
            }


    def process_chunk_safe(self, chunk_data):
        """
        Safe version of process_chunk that handles serialization issues
        chunk_data: dict with 'frames', 'operations', 'chunk_id'
        """
        try:
            import numpy as np
            
            # Ensure frames are proper numpy arrays
            frames = []
            for frame in chunk_data['frames']:
                if frame is not None:
                    if isinstance(frame, np.ndarray):
                        frames.append(frame)
                    else:
                        # Try to convert to numpy array
                        frames.append(np.array(frame))
            
            return self.process_chunk((frames, chunk_data['operations'], chunk_data['chunk_id']))
        except Exception as e:
            print(f"Error in process_chunk_safe: {e}")
            # Return a fallback result
            return {
                'chunk_id': chunk_data.get('chunk_id', -1),
                'processed_frames': chunk_data['frames'],  # Return original frames
                'analytics_data': {
                    'chunk_id': chunk_data.get('chunk_id', -1),
                    'frame_count': len(chunk_data['frames']),
                    'operations': chunk_data['operations'],
                    'processing_time': 0,
                    'analytics_results': [{'error': str(e)}] * len(chunk_data['frames'])
                }
            }