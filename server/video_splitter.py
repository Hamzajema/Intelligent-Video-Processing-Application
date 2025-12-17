import cv2
import os
from typing import List, Tuple
import numpy as np

class VideoSplitter:
    def __init__(self):
        self.supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.MP4', '.AVI', '.MOV', '.MKV']
    
    def split_video(self, video_path: str, chunk_size: int = 100) -> List[List[np.ndarray]]:
        """
        Split video into chunks of frames
        Returns: List of chunks, each chunk is a list of frames
        """
        print(f"Splitting video: {video_path} into chunks of {chunk_size} frames")
        
        # Normalize the path
        video_path = os.path.normpath(video_path)
        
        # Check if file exists
        if not os.path.exists(video_path):
            raise ValueError(f"Video file does not exist: {video_path}")
        
        # Check file size
        file_size = os.path.getsize(video_path)
        if file_size == 0:
            raise ValueError(f"Video file is empty: {video_path}")
            
        print(f"Video file size: {file_size} bytes")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            # Try different backends
            cap = cv2.VideoCapture(video_path, cv2.CAP_FFMPEG)
            if not cap.isOpened():
                cap = cv2.VideoCapture(video_path, cv2.CAP_ANY)
                if not cap.isOpened():
                    raise ValueError(f"Could not open video file with any backend: {video_path}")
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video properties: {width}x{height}, {fps} FPS, {total_frames} frames")
        
        chunks = []
        current_chunk = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            current_chunk.append(frame)
            frame_count += 1
            
            if len(current_chunk) >= chunk_size:
                chunks.append(current_chunk)
                current_chunk = []
        
        # Add remaining frames
        if current_chunk:
            chunks.append(current_chunk)
        
        cap.release()
        print(f"✅ Video split into {len(chunks)} chunks, total frames: {frame_count}")
        return chunks
    
    def split_video_metadata(self, video_path: str) -> dict:
        """Extract video metadata"""
        video_path = os.path.normpath(video_path)
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        metadata = {
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'total_frames': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'duration': int(cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)) if cap.get(cv2.CAP_PROP_FPS) > 0 else 0
        }
        
        cap.release()
        return metadata