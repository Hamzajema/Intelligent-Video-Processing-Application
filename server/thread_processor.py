import threading
import queue
import time
from concurrent.futures import ThreadPoolExecutor
import concurrent.futures

from server.worker import VideoWorker

import atexit
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from server.worker import VideoWorker

class ThreadVideoProcessor:
    def __init__(self, max_workers=4):
        self.max_workers = max_workers
        self.worker_pool = ThreadPoolExecutor(max_workers=max_workers)
    
    def process_chunks_threaded(self, chunks, operations, progress_callback=None):
        """Process chunks using threads instead of processes"""
        print(f"Processing {len(chunks)} chunks using {self.max_workers} threads")
        
        results = []
        completed = 0
        total = len(chunks)
        
        # Submit all chunks to thread pool
        future_to_chunk = {}
        for i, chunk in enumerate(chunks):
            future = self.worker_pool.submit(self._process_single_chunk_thread, chunk, operations, i)
            future_to_chunk[future] = i
        
        # Collect results as they complete
        for future in as_completed(future_to_chunk):
            chunk_id = future_to_chunk[future]
            try:
                result = future.result()
                results.append(result)
                completed += 1
                
                if progress_callback:
                    progress = (completed / total) * 50  # Map to 30-80% range
                    progress_callback(30 + progress, f"Processed {completed}/{total} chunks")
                    
            except Exception as e:
                print(f"Chunk {chunk_id} failed: {e}")
                # Add fallback result for failed chunk
                results.append({
                    'chunk_id': chunk_id,
                    'processed_frames': chunks[chunk_id],  # Return original frames
                    'analytics_data': {
                        'chunk_id': chunk_id,
                        'frame_count': len(chunks[chunk_id]),
                        'operations': operations,
                        'processing_time': 0,
                        'analytics_results': [{'error': str(e)}] * len(chunks[chunk_id])
                    }
                })
                completed += 1
                
                if progress_callback:
                    progress = (completed / total) * 50
                    progress_callback(30 + progress, f"Processed {completed}/{total} chunks (with errors)")
        
        # Sort results by chunk_id for proper reassembly
        results.sort(key=lambda x: x['chunk_id'])
        return results
    
    def _process_single_chunk_thread(self, chunk, operations, chunk_id):
        """Process single chunk in thread"""
        worker = VideoWorker()
        return worker.process_chunk((chunk, operations, chunk_id))

class ThreadManager:
    def __init__(self, max_workers=5):
        self.thread_pool = ThreadPoolExecutor(max_workers=max_workers)
        self.active_threads = {}
        atexit.register(self.shutdown)
    
    def submit_job(self, job_id, target_function, *args, **kwargs):
        """Submit a job to the thread pool"""
        future = self.thread_pool.submit(target_function, *args, **kwargs)
        self.active_threads[job_id] = future
        return future
    
    def shutdown(self):
        """Shutdown the thread pool gracefully"""
        print("Shutting down thread pool...")
        self.thread_pool.shutdown(wait=True)  # Wait for all threads to complete
        print("Thread pool shutdown complete")
