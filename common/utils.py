import time
import json
import os
from datetime import datetime
from typing import Dict, Any
import threading

class ProgressTracker:
    def __init__(self):
        self.progress_data = {}
        self._lock = threading.Lock()
    
    def update_progress(self, job_id: str, progress: float, message: str = ""):
        """Update progress for a job (thread-safe)"""
        with self._lock:
            # Ensure progress is a float between 0 and 100
            progress = max(0.0, min(100.0, float(progress)))
            self.progress_data[job_id] = {
                'progress': progress,
                'progress_text': message,
                'last_updated': time.time()
            }
        print(f"[Progress] Job {job_id[:8]} → {progress}% - {message}")
    
    def get_progress(self, job_id: str) -> Dict[str, Any]:
        """Get progress for a job - returns a simple dict for JSON serialization"""
        progress_data = self.progress_data.get(job_id, {
            'progress': 0,
            'progress_text': 'Job not found or not started',
            'last_updated': time.time()
        })
        
        # Return a simple dict that's easily JSON serializable
        return {
            'progress': progress_data['progress'],
            'progress_text': progress_data['progress_text']
        }

def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"

def get_video_duration(video_path: str) -> float:
    """Get video duration in seconds"""
    try:
        import cv2
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        cap.release()
        
        if fps > 0:
            return frame_count / fps
        return 0
    except Exception:
        return 0

def safe_delete_file(file_path: str):
    """Safely delete a file if it exists"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Warning: Could not delete file {file_path}: {e}")

def create_unique_filename(original_filename: str) -> str:
    """Create a unique filename with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name, ext = os.path.splitext(original_filename)
    return f"{name}_{timestamp}{ext}"

def validate_video_file(file_path: str) -> bool:
    """Validate if file is a valid video file"""
    try:
        import cv2
        cap = cv2.VideoCapture(file_path)
        if not cap.isOpened():
            return False
        
        # Try to read first frame
        ret, frame = cap.read()
        cap.release()
        
        return ret and frame is not None
    except Exception:
        return False