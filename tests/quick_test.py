import requests
import time
import os
import cv2
import numpy as np

def create_test_video(filename, duration=3, fps=10, width=320, height=240):
    """Create a small test video file"""
    print(f"Creating test video: {filename}")
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(filename) if os.path.dirname(filename) else '.', exist_ok=True)
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(filename, fourcc, fps, (width, height))
    
    for i in range(duration * fps):
        # Create a frame with a moving rectangle
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Draw a moving rectangle
        x = int((i / (duration * fps)) * (width - 50))
        cv2.rectangle(frame, (x, 50), (x + 50, 100), (0, 255, 0), -1)
        
        # Add frame number text
        cv2.putText(frame, f'Frame {i}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        out.write(frame)
    
    out.release()
    print(f"✅ Test video created: {filename} ({os.path.getsize(filename)} bytes)")

def test_upload_with_real_video():
    """Test upload with a real video file"""
    base_url = "http://localhost:5050"
    
    # Create a test video
    test_video_path = "test_video.mp4"
    create_test_video(test_video_path, duration=2, fps=5)  # Very short video for quick testing
    
    print("Testing video upload with real video file...")
    
    try:
        with open(test_video_path, 'rb') as f:
            files = {'video': ('test_video.mp4', f, 'video/mp4')}
            data = {'operations': 'grayscale,blur'}
            
            print("Uploading video...")
            response = requests.post(f'{base_url}/upload', files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            job_id = result['job_id']
            print(f"✅ Upload successful! Job ID: {job_id}")
            
            # Monitor progress
            max_attempts = 30
            for attempt in range(max_attempts):
                try:
                    status_response = requests.get(f'{base_url}/status/{job_id}')
                    status_data = status_response.json()
                    
                    progress_info = status_data.get('progress', {})
                    if isinstance(progress_info, dict):
                        progress_percent = progress_info.get('progress', 0)
                        progress_text = progress_info.get('progress_text', '')
                    else:
                        progress_percent = status_data.get('progress', 0)
                        progress_text = status_data.get('message', '')
                    
                    print(f"📊 Progress: {progress_percent}% - {progress_text}")
                    
                    if status_data.get('status') != 'processing':
                        print(f"🎯 Final status: {status_data['status']}")
                        if status_data['status'] == 'completed':
                            print("✅ Processing completed successfully!")
                            
                            # Try to download
                            download_response = requests.get(f'{base_url}/download/{job_id}')
                            if download_response.status_code == 200:
                                output_path = f"downloaded_{job_id}.mp4"
                                with open(output_path, 'wb') as f:
                                    f.write(download_response.content)
                                print(f"✅ Video downloaded to: {output_path}")
                                print(f"✅ Downloaded file size: {os.path.getsize(output_path)} bytes")
                            else:
                                print("⚠️ Could not download video")
                        break
                        
                except Exception as e:
                    print(f"❌ Error checking status: {e}")
                
                time.sleep(2)
            
            if attempt >= max_attempts - 1:
                print("⏰ Timeout: Processing took too long")
                
        else:
            print(f"❌ Upload failed with status {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Upload failed: {e}")
    
    finally:
        # Cleanup
        if os.path.exists(test_video_path):
            os.remove(test_video_path)
            print(f"🧹 Cleaned up test video: {test_video_path}")

if __name__ == '__main__':
    test_upload_with_real_video()