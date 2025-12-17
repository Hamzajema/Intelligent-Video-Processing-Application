import os
import json
import requests

def debug_analytics_files():
    """Debug analytics files and server responses"""
    job_id = "3c0a99af-7a69-44bc-94e9-74da69c9fef1"
    server_url = "http://localhost:5050"
    
    print(f"🔍 Debugging analytics for job: {job_id}")
    
    # Check local files
    processed_dir = "processed"
    analytics_file = f"{job_id}_analytics.json"
    analytics_path = os.path.join(processed_dir, analytics_file)
    
    print(f"\n📁 Local File Check:")
    print(f"  Processed directory exists: {os.path.exists(processed_dir)}")
    
    if os.path.exists(processed_dir):
        files = os.listdir(processed_dir)
        print(f"  Files in processed directory: {files}")
        print(f"  Analytics file exists: {os.path.exists(analytics_path)}")
        
        if os.path.exists(analytics_path):
            file_size = os.path.getsize(analytics_path)
            print(f"  File size: {file_size} bytes")
            
            # Try to read the file
            try:
                with open(analytics_path, 'r') as f:
                    data = json.load(f)
                print(f"  ✅ JSON is valid")
                print(f"  Total frames: {data.get('total_frames', 'N/A')}")
                print(f"  Summary analytics keys: {list(data.get('summary_analytics', {}).keys())}")
            except Exception as e:
                print(f"  ❌ Error reading JSON: {e}")
    
    # Check server endpoints
    print(f"\n🌐 Server Check:")
    endpoints = [
        f"/processed/{analytics_file}",
        "/stats",
        "/jobs"
    ]
    
    for endpoint in endpoints:
        url = f"{server_url}{endpoint}"
        try:
            response = requests.get(url)
            print(f"  {endpoint}: {response.status_code}")
            if response.status_code != 200:
                print(f"    Error: {response.text}")
        except Exception as e:
            print(f"  {endpoint}: ❌ {e}")

if __name__ == "__main__":
    debug_analytics_files()