from flask import Flask, render_template, request, jsonify, send_file
import requests
import os
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Server configuration
SERVER_URL = 'http://localhost:5050'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload')
def upload_page():
    return render_template('upload.html')

@app.route('/results')
def results_page():
    return render_template('results.html')

@app.route('/api/upload', methods=['POST'])
def api_upload():
    """Handle video upload via API"""
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400
    
    video_file = request.files['video']
    operations = request.form.get('operations', ['grayscale'])
    
    if isinstance(operations, str):
        operations = [operations]
    
    # Prepare form data
    files = {'video': (video_file.filename, video_file.stream, video_file.mimetype)}
    data = {'operations': ','.join(operations)}
    
    # Send to processing server
    try:
        response = requests.post(f'{SERVER_URL}/upload', files=files, data=data)
        return jsonify(response.json()), response.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({'error': 'Cannot connect to processing server'}), 500

@app.route('/api/status/<job_id>')
def api_status(job_id):
    """Get job status"""
    try:
        response = requests.get(f'{SERVER_URL}/status/{job_id}')
        return jsonify(response.json()), response.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({'error': 'Cannot connect to processing server'}), 500

@app.route('/api/stats')
def api_stats():
    """Get system statistics"""
    try:
        response = requests.get(f'{SERVER_URL}/stats')
        return jsonify(response.json()), response.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({'error': 'Cannot connect to processing server'}), 500

@app.route('/download/<job_id>')
def download_video(job_id):
    """Download processed video"""
    try:
        response = requests.get(f'{SERVER_URL}/download/{job_id}', stream=True)
        if response.status_code == 200:
            return send_file(
                response.raw,
                download_name=f'processed_{job_id}.mp4',
                as_attachment=True
            )
        return jsonify({'error': 'Video not available'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=5001, debug=True)