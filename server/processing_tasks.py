import cv2
import numpy as np
import time
from multiprocessing import Pool, get_context
import os

def create_simple_worker():
    """Create a simple worker function that doesn't use unpickleable objects"""
    def process_frame(args):
        frame, operation = args
        if operation == 'grayscale':
            return cv2.cvtColor(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        elif operation == 'blur':
            return cv2.GaussianBlur(frame, (15, 15), 0)
        elif operation == 'flip':
            return cv2.flip(frame, 1)
        return frame
    
    return process_frame

def quick_performance_test():
    """Quick test without complex OpenCV objects"""
    print("Running Quick Performance Test...")
    
    # Generate test data
    frames = [np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8) for _ in range(100)]
    operations = ['grayscale', 'blur', 'flip']
    
    # Sequential processing
    start_time = time.time()
    sequential_results = []
    worker = create_simple_worker()
    
    for frame in frames:
        result = worker((frame, 'grayscale'))
        sequential_results.append(result)
    
    seq_time = time.time() - start_time
    print(f"Sequential processing: {seq_time:.2f}s")
    
    # Parallel processing
    start_time = time.time()
    
    ctx = get_context('spawn')
    with ctx.Pool(processes=4) as pool:
        args = [(frame, 'grayscale') for frame in frames]
        parallel_results = pool.map(create_simple_worker(), args)
    
    par_time = time.time() - start_time
    print(f"Parallel processing (4 workers): {par_time:.2f}s")
    print(f"Speedup: {seq_time/par_time:.2f}x")
    
    return seq_time, par_time

if __name__ == '__main__':
    quick_performance_test()