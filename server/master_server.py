import os
import uuid
import threading
from flask import Flask, request, jsonify, send_file
import json
import time
from flask_cors import CORS  # Add this import

from common.config import Config
from server.video_splitter import VideoSplitter
from server.aggregator import ResultAggregator
from common.utils import ProgressTracker
from server.thread_processor import ThreadVideoProcessor

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_UPLOAD_SIZE
CORS(app, origins=["http://localhost:5001", "http://127.0.0.1:5001"])
class MasterServer:
    def __init__(self):
        # Remove multiprocessing.Manager - use regular dicts with threading locks
        self.active_jobs = {}
        self.job_results = {}
        
        # Use threading locks for thread safety
        self._jobs_lock = threading.Lock()
        self._results_lock = threading.Lock()
        
        # Use a simple dictionary for progress tracking
        self.progress_tracker = ProgressTracker()
        
        # Initialize components
        self.video_splitter = VideoSplitter()
        self.result_aggregator = ResultAggregator()
        self.thread_processor = ThreadVideoProcessor(max_workers=Config.MAX_WORKERS)

        print(f"Master Server initialized with {Config.MAX_WORKERS} workers")

    @staticmethod
    def convert_sets(obj):
        """Convert sets to lists for JSON serialization"""
        if isinstance(obj, set):
            return list(obj)
        elif isinstance(obj, dict):
            return {k: MasterServer.convert_sets(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [MasterServer.convert_sets(v) for v in obj]
        else:
            return obj

    def process_video_job(self, job_id, video_path, operations):
        """Main video processing pipeline - runs in separate thread"""
        try:
            print(f"Starting processing job {job_id} for file {os.path.basename(video_path)}")
            
            # Update job status
            self.progress_tracker.update_progress(job_id, 10, "Splitting video into chunks")
            
            # Step 1: Split video into chunks
            chunks = self.video_splitter.split_video(video_path, Config.CHUNK_SIZE)
            
            # Step 2: Process chunks using thread-based processing
            self.progress_tracker.update_progress(job_id, 30, "Processing video chunks")
            processed_chunks = self._process_chunks_parallel_improved(chunks, operations, job_id)
            
            if not processed_chunks:
                raise Exception("No chunks were processed successfully")
            
            # Step 3: Aggregate results
            self.progress_tracker.update_progress(job_id, 80, "Aggregating results")
            output_path = self.result_aggregator.aggregate(processed_chunks, job_id)
            
            # Verify the output file was created
            if not os.path.exists(output_path):
                raise Exception(f"Output video file was not created: {output_path}")
            
            file_size = os.path.getsize(output_path)
            print(f"✅ Output video created: {output_path} ({file_size} bytes)")
            
            # Step 4: Finalize - Store results BEFORE updating progress to 100%
            with self._results_lock:
                self.job_results[job_id] = {
                    'status': 'completed',
                    'output_path': output_path,
                    'processing_time': time.time() - self.progress_tracker.progress_data[job_id].get('start_time', time.time()),
                    'frames_processed': sum(len(chunk['processed_frames']) for chunk in processed_chunks),
                    'file_size': file_size
                }
            
            # Update progress to 100% AFTER storing results
            self.progress_tracker.update_progress(job_id, 100, "Processing complete")
            
            print(f"✅ Job {job_id} completed successfully and stored in results")
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            print(f"❌ Job {job_id} failed: {error_msg}")
            
            # Store failure result
            with self._results_lock:
                self.job_results[job_id] = {
                    'status': 'failed',
                    'error': str(e)
                }
            
            self.progress_tracker.update_progress(job_id, 0, error_msg)


    def _process_chunks_threaded(self, chunks, operations, job_id):
        """Use thread-based processing"""
        print("Using thread-based parallel processing")
        
        def progress_callback(progress, message):
            actual_progress = 30 + progress * 0.5  # Map to 30-80% range
            self.progress_tracker.update_progress(job_id, actual_progress, message)
        
        return self.thread_processor.process_chunks_threaded(
            chunks, operations, progress_callback
        )

    def _process_chunks_parallel_improved(self, chunks, operations, job_id):
        """Use thread-based processing to avoid multiprocessing issues"""
        return self._process_chunks_threaded(chunks, operations, job_id)

    def _process_chunks_sequential(self, chunks, operations, job_id):
        """Fallback sequential processing"""
        print("Falling back to sequential processing due to multiprocessing issues")
        from server.worker import VideoWorker
        
        results = []
        total_chunks = len(chunks)
        
        for i, chunk in enumerate(chunks):
            try:
                worker = VideoWorker()
                result = worker.process_chunk((chunk, operations, i))
                results.append(result)
                
                # Update progress
                progress = 30 + (i + 1) / total_chunks * 50
                self.progress_tracker.update_progress(
                    job_id, progress, f"Sequentially processed {i+1}/{total_chunks} chunks"
                )
                
            except Exception as e:
                print(f"Sequential chunk {i} failed: {e}")
                # Continue with other chunks even if one fails
        
        return results

# Create master server instance BEFORE defining routes
master_server = MasterServer()

@app.route('/')
def home():
    """Home endpoint"""
    return jsonify({
        'message': 'Distributed Video Processing Server',
        'status': 'running',
        'endpoints': {
            '/upload': 'POST - Upload video for processing',
            '/status/<job_id>': 'GET - Check processing status',
            '/download/<job_id>': 'GET - Download processed video',
            '/stats': 'GET - System statistics',
            '/jobs': 'GET - List all jobs'
        }
    })

@app.route('/upload', methods=['POST'])
def upload_video():
    """Handle video upload and start processing"""
    try:
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided'}), 400
        
        video_file = request.files['video']
        operations = request.form.get('operations', 'grayscale').split(',')
        
        if video_file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Generate job ID and save file
        job_id = str(uuid.uuid4())
        filename = f"{job_id}_{video_file.filename}"
        
        # Use os.path.join for cross-platform path handling
        video_path = os.path.join(Config.UPLOAD_FOLDER, filename)
        
        # Ensure upload directory exists
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        
        # Save the file
        video_file.save(video_path)
        
        # Verify the file was saved
        if not os.path.exists(video_path):
            return jsonify({'error': f'Failed to save video file to {video_path}'}), 500
            
        file_size = os.path.getsize(video_path)
        print(f"✅ Video saved: {video_path} ({file_size} bytes)")
        
        # Initialize progress tracking
        master_server.progress_tracker.update_progress(job_id, 0, "Starting processing")
        master_server.progress_tracker.progress_data[job_id]['start_time'] = time.time()
        
        # Start processing in background thread
        processing_thread = threading.Thread(
            target=master_server.process_video_job,
            args=(job_id, video_path, operations)
        )
        processing_thread.daemon = True
        processing_thread.start()
        
        print(f"✅ Started processing job {job_id} for file {filename}")
        
        return jsonify({
            'job_id': job_id,
            'status': 'processing_started',
            'message': 'Video upload successful, processing started',
            'file_size': file_size
        })
        
    except Exception as e:
        print(f"❌ Upload error: {e}")
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500
    

@app.route('/status/<job_id>', methods=['GET'])
def get_status(job_id):
    """Get processing status for a job"""
    try:
        progress = master_server.progress_tracker.get_progress(job_id)
        
        # Check if job is in results (completed or failed)
        with master_server._results_lock:
            if job_id in master_server.job_results:
                result = master_server.job_results[job_id]
                
                # Add file existence info for completed jobs
                if result['status'] == 'completed':
                    output_path = result.get('output_path', '')
                    file_exists = os.path.exists(output_path) if output_path else False
                    file_size = os.path.getsize(output_path) if file_exists else 0
                    
                    result['file_info'] = {
                        'output_path': output_path,
                        'file_exists': file_exists,
                        'file_size': file_size,
                        'file_path_absolute': os.path.abspath(output_path) if output_path else ''
                    }
                
                return jsonify({
                    'job_id': job_id,
                    'status': result['status'],
                    'progress': progress,
                    'result': result
                })
        
        # Check if job is in progress but not yet in results
        if job_id in master_server.progress_tracker.progress_data:
            progress_data = master_server.progress_tracker.progress_data[job_id]
            if progress_data.get('progress', 0) >= 100:
                # Job should be completed but not in results - this indicates a bug
                return jsonify({
                    'job_id': job_id,
                    'status': 'processing_error',
                    'progress': progress,
                    'error': 'Job processing completed but results not stored properly'
                })
        
        # Job is still processing
        return jsonify({
            'job_id': job_id,
            'status': 'processing',
            'progress': progress
        })
        
    except Exception as e:
        print(f"Error in status endpoint for job {job_id}: {e}")
        return jsonify({
            'job_id': job_id,
            'status': 'error',
            'error': str(e),
            'progress': {'progress': 0, 'progress_text': 'Error retrieving status'}
        }), 500
    

@app.route('/download/<job_id>', methods=['GET'])
def download_video(job_id):
    """Download processed video"""
    try:
        print(f"📥 Download request for job: {job_id}")
        
        with master_server._results_lock:
            if job_id not in master_server.job_results:
                print(f"❌ Job {job_id} not found in results")
                return jsonify({'error': 'Job not found or processing not completed'}), 404
            
            result = master_server.job_results[job_id]
            print(f"📁 Job result: {result}")
            
            if result['status'] != 'completed':
                print(f"❌ Job {job_id} status is {result['status']}, not completed")
                return jsonify({'error': f'Video processing not completed. Status: {result["status"]}'}), 400
            
            output_path = result['output_path']
            print(f"📂 Looking for file: {output_path}")
            
            # FIX: Proper path handling for Windows
            # Replace double backslashes with single backslashes
            if '\\\\' in output_path:
                output_path = output_path.replace('\\\\', '\\')
            
            # Normalize the path
            output_path = os.path.normpath(output_path)
            
            # Convert to absolute path to be sure
            output_path = os.path.abspath(output_path)
            
            print(f"📂 Normalized path: {output_path}")
            
            if not os.path.exists(output_path):
                print(f"❌ File does not exist: {output_path}")
                print(f"📁 Current working directory: {os.getcwd()}")
                
                # Check if file exists with different path variations
                processed_dir = "processed"
                if os.path.exists(processed_dir):
                    files = os.listdir(processed_dir)
                    print(f"📁 Files in processed directory: {files}")
                    
                    # Look for the file with the job ID
                    matching_files = [f for f in files if job_id in f]
                    print(f"📁 Files matching job ID: {matching_files}")
                    
                    if matching_files:
                        # Try the correct path
                        correct_path = os.path.join(processed_dir, matching_files[0])
                        correct_path = os.path.abspath(correct_path)
                        print(f"🔄 Trying alternative path: {correct_path}")
                        
                        if os.path.exists(correct_path):
                            output_path = correct_path
                            print(f"✅ Found file at alternative path: {output_path}")
                        else:
                            return jsonify({'error': f'Processed video file not found. Tried: {output_path}'}), 404
                    else:
                        return jsonify({'error': f'No files found for job {job_id} in processed directory'}), 404
                else:
                    return jsonify({'error': f'Processed directory does not exist: {processed_dir}'}), 404
            
            file_size = os.path.getsize(output_path)
            print(f"✅ File found: {output_path} ({file_size} bytes)")
            
            # Get the original filename for download
            original_filename = f"processed_{job_id}.mp4"
            
            # FIX: Use the correct path with single backslashes
            return send_file(
                output_path,
                as_attachment=True,
                download_name=original_filename,
                mimetype='video/mp4'
            )
        
    except Exception as e:
        print(f"❌ Download error for job {job_id}: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Download failed: {str(e)}'}), 500

@app.route('/stats', methods=['GET'])
def get_system_stats():
    """Get system statistics"""
    try:
        active_jobs = len([job_id for job_id in master_server.progress_tracker.progress_data 
                          if master_server.progress_tracker.progress_data[job_id]['progress'] < 100])
        
        with master_server._results_lock:
            completed_jobs = len(master_server.job_results)
        
        return jsonify({
            'active_jobs': active_jobs,
            'completed_jobs': completed_jobs,
            'available_workers': Config.MAX_WORKERS,
            'status': 'running'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/jobs', methods=['GET'])
def get_all_jobs():
    """Get all jobs with their status"""
    try:
        jobs = []
        
        # Add active jobs from progress tracker
        for job_id, progress_data in master_server.progress_tracker.progress_data.items():
            jobs.append({
                'job_id': job_id,
                'status': 'processing',
                'progress': progress_data.get('progress', 0),
                'message': progress_data.get('progress_text', ''),
                'last_updated': progress_data.get('last_updated', time.time())
            })
        
        # Add completed/failed jobs from job_results
        with master_server._results_lock:
            for job_id, result in master_server.job_results.items():
                jobs.append({
                    'job_id': job_id,
                    'status': result.get('status', 'unknown'),
                    'progress': 100 if result.get('status') == 'completed' else 0,
                    'result': result,
                    'last_updated': time.time()
                })
        
        return jsonify({'jobs': jobs})
        
    except Exception as e:
        print(f"Error in jobs endpoint: {e}")
        return jsonify({'error': str(e), 'jobs': []}), 500

@app.route('/debug/jobs', methods=['GET'])
def debug_jobs():
    """Debug endpoint to see all job data"""
    try:
        debug_info = {
            'progress_tracker_jobs': list(master_server.progress_tracker.progress_data.keys()),
            'job_results_keys': list(master_server.job_results.keys()),
            'progress_data': {},
            'job_results': {}
        }
        
        # Add progress data
        for job_id, progress_data in master_server.progress_tracker.progress_data.items():
            debug_info['progress_data'][job_id] = {
                'progress': progress_data.get('progress', 0),
                'message': progress_data.get('progress_text', ''),
                'in_results': job_id in master_server.job_results
            }
        
        # Add job results
        for job_id, result in master_server.job_results.items():
            debug_info['job_results'][job_id] = result
        
        return jsonify(debug_info)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/processed/<filename>')
def serve_processed_file(filename):
    """Serve processed files (analytics JSON, etc.)"""
    try:
        print(f"📁 Serving processed file request: {filename}")
        
        # Security check - only allow JSON files
        if not filename.endswith('.json'):
            return jsonify({'error': 'Only JSON files are allowed'}), 400
        
        # FIX: Proper path handling for Windows
        file_path = os.path.join(Config.PROCESSED_FOLDER, filename)
        
        # Fix the double backslash issue
        file_path = os.path.normpath(file_path)
        
        # Additional fix: Replace any remaining double backslashes
        if '\\\\' in file_path:
            file_path = file_path.replace('\\\\', '\\')
        
        # Convert to absolute path to be sure
        file_path = os.path.abspath(file_path)
        
        print(f"📁 Normalized file path: {file_path}")
        print(f"📁 Processed folder: {Config.PROCESSED_FOLDER}")
        print(f"📁 Processed folder exists: {os.path.exists(Config.PROCESSED_FOLDER)}")
        
        # Check if processed folder exists
        if not os.path.exists(Config.PROCESSED_FOLDER):
            print(f"❌ Processed folder does not exist: {Config.PROCESSED_FOLDER}")
            # Try to create it
            os.makedirs(Config.PROCESSED_FOLDER, exist_ok=True)
            print(f"✅ Created processed folder: {Config.PROCESSED_FOLDER}")
        
        # List files in processed directory for debugging
        processed_files = os.listdir(Config.PROCESSED_FOLDER)
        print(f"📁 Files in processed directory: {len(processed_files)} files")
        
        # Check if our specific file exists
        if not os.path.exists(file_path):
            print(f"❌ File does not exist: {file_path}")
            
            # Try alternative path construction
            alt_path = os.path.abspath(os.path.join('.', 'processed', filename))
            print(f"🔄 Trying alternative path: {alt_path}")
            
            if os.path.exists(alt_path):
                file_path = alt_path
                print(f"✅ Found file at alternative path: {file_path}")
            else:
                # List all analytics files to help debug
                analytics_files = [f for f in processed_files if f.endswith('_analytics.json')]
                print(f"📁 Available analytics files: {analytics_files}")
                return jsonify({'error': f'File not found. Tried: {file_path}'}), 404
        
        file_size = os.path.getsize(file_path)
        print(f"✅ File found: {file_path} ({file_size} bytes)")
        
        # Try to read the file to ensure it's valid JSON
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
            print(f"✅ JSON validation successful")
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON in file: {e}")
            return jsonify({'error': 'Invalid JSON file'}), 500
        except UnicodeDecodeError as e:
            print(f"❌ Encoding error: {e}")
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    json_data = json.load(f)
                print(f"✅ JSON validation successful with latin-1 encoding")
            except Exception as e2:
                print(f"❌ Still cannot read file: {e2}")
                return jsonify({'error': 'Cannot read file encoding'}), 500
        
        return send_file(file_path, mimetype='application/json')
        
    except Exception as e:
        print(f"❌ Error serving processed file {filename}: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

def main():
    """Main function to run the server"""
    # Ensure directories exist
    Config.create_directories()

    print("Starting Distributed Video Processing Server...")
    print(f"Upload folder: {Config.UPLOAD_FOLDER}")
    print(f"Processed folder: {Config.PROCESSED_FOLDER}")
    print(f"Server running on: http://{Config.HOST}:{Config.PORT}")
    print("Available endpoints:")
    print("  GET  /          - Server info")
    print("  POST /upload    - Upload video")
    print("  GET  /status/*  - Check job status")
    print("  GET  /download/* - Download result")
    print("  GET  /stats     - System stats")
    print("  GET  /jobs      - List all jobs")

    # Run Flask app
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG, threaded=True)

if __name__ == '__main__':
    main()