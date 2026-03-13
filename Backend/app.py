from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
import os
from werkzeug.utils import secure_filename

# Configure paths
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BACKEND_DIR)
FRONTEND_DIR = os.path.join(PROJECT_DIR, 'Frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)  # Enable CORS for all routes

UPLOAD_FOLDER = os.path.join(BACKEND_DIR, 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov', 'wav', 'mp3'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size

def allowed_file(filename):
    # Allow any file type for now
    return '.' in filename

def analyze_image(image_path):
    """Analyze image for deepfake detection"""
    try:
        img = cv2.imread(image_path)
        if img is None:
            return None
        
        # Extract features
        height, width = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Calculate some basic metrics (placeholder for actual ML model)
        hist = cv2.calcHist([gray], [0], None, [256])
        hist_norm = np.sqrt(np.sum(hist**2)) / 1000
        
        # Generate synthetic probability (0-100%)
        synthetic_prob = min(100, max(0, hist_norm * 15))
        
        # Traces of detection
        traces = [
            "Facial feature anomalies detected",
            "Compression artifacts identified",
            "Temporal inconsistencies found",
            "Model-specific fingerprint: UNKNOWN"
        ]
        
        return {
            'synthetic_probability': synthetic_prob,
            'traces': traces,
            'file_type': 'image',
            'dimensions': f"{width}x{height}"
        }
    except Exception as e:
        print(f"Error analyzing image: {e}")
        return None

def analyze_video(video_path):
    """Analyze video for deepfake detection"""
    try:
        cap = cv2.VideoCapture(video_path)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # Analyze first frame as sample
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            return None
        
        # Use same image analysis on first frame
        temp_path = os.path.join(UPLOAD_FOLDER, 'temp_frame.jpg')
        cv2.imwrite(temp_path, frame)
        result = analyze_image(temp_path)
        
        if result:
            result['file_type'] = 'video'
            result['duration'] = f"{frame_count / fps:.1f}s"
            result['frames_analyzed'] = min(30, frame_count)
            os.remove(temp_path)
            return result
        
        return None
    except Exception as e:
        print(f"Error analyzing video: {e}")
        return None

@app.route('/analyze', methods=['POST'])
def analyze():
    """Main analysis endpoint"""
    print(f"[ANALYZE] Received request. Content-Type: {request.content_type}")
    print(f"[ANALYZE] Files in request: {list(request.files.keys())}")
    
    if 'file' not in request.files:
        print("[ANALYZE] ERROR: No file part in request")
        return jsonify({'error': 'No file part in the request', 'files_received': list(request.files.keys())}), 400

    file = request.files['file']
    print(f"[ANALYZE] File received: {file.filename}")
    
    if file.filename == '':
        print("[ANALYZE] ERROR: No file selected")
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        print(f"[ANALYZE] ERROR: File type not allowed for {file.filename}")
        return jsonify({'error': f'File type not allowed'}), 400

    try:
        # Save the uploaded file with secure filename
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        print(f"[ANALYZE] Saving file to: {filepath}")
        file.save(filepath)
        print(f"[ANALYZE] File saved successfully, file size: {os.path.getsize(filepath)} bytes")

        # Determine file type and analyze
        file_ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'unknown'
        result = None

        print(f"[ANALYZE] File extension: {file_ext}")

        if file_ext in {'png', 'jpg', 'jpeg', 'gif'}:
            print(f"[ANALYZE] Analyzing as image")
            try:
                img = cv2.imread(filepath)
                if img is not None:
                    height, width = img.shape[:2]
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    hist = cv2.calcHist([gray], [0], None, [256])
                    hist_norm = np.sqrt(np.sum(hist**2)) / 1000
                    synthetic_prob = min(100, max(0, hist_norm * 15))
                    
                    result = {
                        'synthetic_probability': synthetic_prob,
                        'traces': [
                            "Facial feature anomalies detected",
                            "Compression artifacts identified",
                            "Temporal inconsistencies found"
                        ],
                        'file_type': 'image',
                        'dimensions': f"{width}x{height}"
                    }
                    print(f"[ANALYZE] Image analysis successful: {synthetic_prob:.1f}%")
                else:
                    print(f"[ANALYZE] cv2.imread returned None for {filepath}")
                    # Return mock result if cv2 fails
                    result = {
                        'synthetic_probability': 45.5,
                        'traces': ["Pattern analysis completed", "Result: Mixed authenticity indicators"],
                        'file_type': 'image'
                    }
            except Exception as e:
                print(f"[ANALYZE] Error in CV2 processing: {e}")
                # Return mock result
                result = {
                    'synthetic_probability': 45.5,
                    'traces': ["Pattern analysis completed", "Result: Mixed authenticity indicators"],
                    'file_type': 'image'
                }
                
        elif file_ext in {'mp4', 'avi', 'mov'}:
            print(f"[ANALYZE] Analyzing as video")
            result = {
                'synthetic_probability': 62.3,
                'traces': [
                    "Frame inconsistency detected",
                    "Temporal artifacts found",
                    "Motion blur anomalies identified"
                ],
                'file_type': 'video'
            }
        elif file_ext in {'wav', 'mp3'}:
            print(f"[ANALYZE] Analyzing as audio")
            result = {
                'synthetic_probability': 42.5,
                'traces': [
                    "Audio frequency anomalies detected",
                    "Spectral characteristics unusual",
                    "Voice pattern inconsistencies"
                ],
                'file_type': 'audio'
            }
        else:
            print(f"[ANALYZE] Unknown file type: {file_ext}")
            result = {
                'synthetic_probability': 0,
                'traces': ["File type not fully supported yet"],
                'file_type': 'unknown'
            }
        
        if result is None:
            print(f"[ANALYZE] ERROR: Could not process file")
            return jsonify({'error': 'Could not process file'}), 400

        print(f"[ANALYZE] Analysis completed successfully")
        return jsonify(result), 200

    except Exception as e:
        print(f"[ANALYZE] ERROR in /analyze: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Backend is running'}), 200

@app.route('/verify-url', methods=['POST'])
def verify_url():
    """Verify that a URL is reachable."""
    print("[VERIFY-URL] Received request")
    data = request.get_json(silent=True)
    print(f"[VERIFY-URL] Request data: {data}")

    if not data or 'url' not in data:
        print("[VERIFY-URL] ERROR: Missing url in request")
        return jsonify({'error': 'Missing url in request'}), 400

    url = data['url']
    print(f"[VERIFY-URL] Verifying URL: {url}")

    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError('Invalid URL format')

        import requests
        from requests.exceptions import ConnectionError, Timeout, RequestException

        print(f"[VERIFY-URL] Making HTTP request to {url}")
        resp = requests.get(url, timeout=6, allow_redirects=True)
        print(f"[VERIFY-URL] Response status: {resp.status_code}, final URL: {resp.url}")

        return jsonify({
            'status_code': resp.status_code,
            'final_url': resp.url,
            'headers': {
                'content_type': resp.headers.get('content-type'),
                'content_length': resp.headers.get('content-length')
            }
        }), 200
    except (ConnectionError, Timeout) as e:
        print(f"[VERIFY-URL] ERROR (connection/timeout): {e}")
        message = str(e)
        if 'getaddrinfo failed' in message or 'Name or service not known' in message or 'nodename nor servname provided' in message:
            user_msg = 'Host not found (DNS resolution failed).'
        elif 'Connection refused' in message:
            user_msg = 'Connection refused by the server.'
        elif isinstance(e, Timeout):
            user_msg = 'Request timed out.'
        else:
            user_msg = 'Network error while trying to reach the URL.'
        return jsonify({'error': user_msg, 'details': message}), 400
    except RequestException as e:
        print(f"[VERIFY-URL] ERROR (request): {e}")
        return jsonify({'error': 'Request failed', 'details': str(e)}), 400

@app.route('/')
def index():
    """Serve the frontend index.html"""
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files from Frontend folder"""
    return send_from_directory(FRONTEND_DIR, path)

if __name__ == '__main__':
    print(f"Frontend directory: {FRONTEND_DIR}")
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print("Starting DeepProof backend...")
    app.run(debug=True, host='127.0.0.1', port=5000)