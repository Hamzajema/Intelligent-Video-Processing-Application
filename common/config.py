import multiprocessing as mp
import os

class Config:
    # Server Configuration
    HOST = 'localhost'
    PORT = 5050
    DEBUG = True
    
    # Processing Configuration
    MAX_WORKERS = mp.cpu_count()
    CHUNK_SIZE = 100  # frames per chunk
    MAX_UPLOAD_SIZE = 500 * 1024 * 1024  # 500MB
    
    # Path Configuration
    UPLOAD_FOLDER = 'uploads'
    PROCESSED_FOLDER = 'processed'
    TEMP_FOLDER = 'temp'
    
    # Analytics Configuration
    ENABLE_FACE_DETECTION = True
    ENABLE_OBJECT_DETECTION = True
    ENABLE_MOTION_ANALYSIS = True
    
    # Performance Monitoring
    MONITOR_CPU_USAGE = True
    MONITOR_MEMORY_USAGE = True
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories"""
        for folder in [cls.UPLOAD_FOLDER, cls.PROCESSED_FOLDER, cls.TEMP_FOLDER]:
            os.makedirs(folder, exist_ok=True)