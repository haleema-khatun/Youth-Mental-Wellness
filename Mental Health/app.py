from flask import Flask, render_template, request, jsonify, session
from flask_session import Session
import os
from dotenv import load_dotenv
import cv2
import numpy as np
from PIL import Image
import io
import base64
from werkzeug.utils import secure_filename
from emotion_detector import EmotionDetector
from wellness_recommender import WellnessRecommender
from therapeutic_chatbot import TherapeuticChatbot
import uuid
import tempfile
import shutil
import time

load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here')

# Configure session to persist data
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_USE_SIGNER'] = True
app.config['SESSION_KEY_PREFIX'] = 'mindful_moments:'
app.config['SESSION_FILE_DIR'] = './flask_session'

# Initialize Flask-Session
Session(app)

# Configuration
UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', 'temp_uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov'}
MAX_FILE_SIZE = int(os.environ.get('MAX_FILE_SIZE', 16 * 1024 * 1024))  # 16MB default

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize components
emotion_detector = EmotionDetector()
wellness_recommender = WellnessRecommender()
therapeutic_chatbot = TherapeuticChatbot()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def cleanup_temp_files():
    """Clean up temporary files after processing"""
    if os.path.exists(UPLOAD_FOLDER):
        shutil.rmtree(UPLOAD_FOLDER)
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        # Generate unique session ID for privacy
        session_id = str(uuid.uuid4())
        session['session_id'] = session_id
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, f"{session_id}_{filename}")
        file.save(file_path)
        
        # Process the image/video
        result = emotion_detector.analyze_emotion(file_path)
        
        # Get wellness recommendations based on detected emotions
        recommendations = wellness_recommender.get_recommendations(result['emotions'])
        
        # Save to emotion history
        try:
            history_data = {
                'emotions': result['emotions'],
                'dominant_emotion': result.get('dominant_emotion', 'Neutral'),
                'confidence': result['confidence'],
                'source': 'upload',
                'timestamp': int(time.time() * 1000)
            }
            
            # Store in session (in production, use a database)
            if 'emotion_history' not in session:
                session['emotion_history'] = []
            
            session['emotion_history'].append(history_data)
            
            # Keep only last 100 entries
            if len(session['emotion_history']) > 100:
                session['emotion_history'] = session['emotion_history'][-100:]
                
        except Exception as e:
            print(f"Warning: Could not save to emotion history: {str(e)}")
        
        # Clean up temporary file immediately
        os.remove(file_path)
        
        # Return results
        return jsonify({
            'success': True,
            'emotions': result['emotions'],
            'confidence': result['confidence'],
            'recommendations': recommendations,
            'session_id': session_id,
            'dominant_emotion': result.get('dominant_emotion', 'Neutral')
        })
        
    except Exception as e:
        # Clean up on error
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({'error': str(e)}), 500

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/resources')
def resources():
    return render_template('resources.html')

@app.route('/realtime')
def realtime():
    return render_template('realtime.html')

@app.route('/analyze_frame', methods=['POST'])
def analyze_frame():
    """Analyze emotion from base64 encoded frame"""
    try:
        data = request.get_json()
        if not data or 'frame' not in data:
            return jsonify({'error': 'No frame data provided'}), 400
        
        # Decode base64 image
        import base64
        frame_data = data['frame'].split(',')[1]  # Remove data:image/jpeg;base64, prefix
        image_data = base64.b64decode(frame_data)
        
        # Save temporary image
        temp_path = os.path.join(UPLOAD_FOLDER, f"temp_frame_{uuid.uuid4().hex}.jpg")
        with open(temp_path, 'wb') as f:
            f.write(image_data)
        
        # Analyze emotion
        result = emotion_detector.analyze_emotion(temp_path)
        
        # Save to emotion history (only if face is detected and confidence is reasonable)
        if result.get('face_detected', False) and result.get('confidence', 0) > 0.3:
            try:
                history_data = {
                    'emotions': result['emotions'],
                    'dominant_emotion': result.get('dominant_emotion', 'Neutral'),
                    'confidence': result['confidence'],
                    'source': 'realtime',
                    'timestamp': int(time.time() * 1000)
                }
                
                # Store in session (in production, use a database)
                if 'emotion_history' not in session:
                    session['emotion_history'] = []
                
                session['emotion_history'].append(history_data)
                
                # Keep only last 100 entries
                if len(session['emotion_history']) > 100:
                    session['emotion_history'] = session['emotion_history'][-100:]
                    
            except Exception as e:
                print(f"Warning: Could not save to emotion history: {str(e)}")
        
        # Clean up
        os.remove(temp_path)
        
        return jsonify({
            'success': True,
            'emotions': result['emotions'],
            'confidence': result['confidence'],
            'dominant_emotion': result.get('dominant_emotion', 'Neutral'),
            'face_detected': result.get('face_detected', False)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/emotion_history')
def emotion_history():
    return render_template('emotion_history.html')

@app.route('/batch_upload')
def batch_upload_page():
    return render_template('batch_upload.html')

@app.route('/performance')
def performance_page():
    return render_template('performance.html')

@app.route('/api/emotion_history', methods=['GET', 'POST'])
def api_emotion_history():
    """API endpoint for emotion history tracking"""
    try:
        if request.method == 'POST':
            # Store emotion data
            data = request.get_json()
            if not data or 'emotions' not in data:
                return jsonify({'error': 'No emotion data provided'}), 400
            
            # In a real application, you would store this in a database
            # For now, we'll use session storage
            if 'emotion_history' not in session:
                session['emotion_history'] = []
            
            emotion_entry = {
                'timestamp': data.get('timestamp', int(time.time() * 1000)),
                'emotions': data['emotions'],
                'dominant_emotion': data.get('dominant_emotion', 'Neutral'),
                'confidence': data.get('confidence', 0.5),
                'source': data.get('source', 'upload')  # 'upload', 'realtime', 'batch'
            }
            
            session['emotion_history'].append(emotion_entry)
            
            # Keep only last 100 entries to prevent session bloat
            if len(session['emotion_history']) > 100:
                session['emotion_history'] = session['emotion_history'][-100:]
            
            return jsonify({'success': True, 'entry_id': len(session['emotion_history']) - 1})
        
        else:
            # GET request - retrieve emotion history
            history = session.get('emotion_history', [])
            
            # Filter by date range if provided
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            
            if start_date or end_date:
                filtered_history = []
                for entry in history:
                    entry_time = entry['timestamp']
                    if start_date and entry_time < int(start_date):
                        continue
                    if end_date and entry_time > int(end_date):
                        continue
                    filtered_history.append(entry)
                history = filtered_history
            
            return jsonify({
                'success': True,
                'history': history,
                'total_entries': len(history)
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/emotion_history', methods=['DELETE'])
def clear_emotion_history():
    """Clear all emotion history"""
    try:
        session['emotion_history'] = []
        return jsonify({'success': True, 'message': 'Emotion history cleared'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/batch_upload', methods=['POST'])
def batch_upload():
    """Process multiple files in batch"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files uploaded'}), 400
        
        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            return jsonify({'error': 'No files selected'}), 400
        
        # Limit batch size
        max_files = int(os.environ.get('MAX_BATCH_FILES', 10))
        if len(files) > max_files:
            return jsonify({'error': f'Maximum {max_files} files allowed per batch'}), 400
        
        results = []
        processed_count = 0
        errors = []
        
        for i, file in enumerate(files):
            try:
                if not allowed_file(file.filename):
                    errors.append(f"File {i+1} ({file.filename}): Invalid file type")
                    continue
                
                # Generate unique filename
                session_id = str(uuid.uuid4())
                filename = secure_filename(file.filename)
                file_path = os.path.join(UPLOAD_FOLDER, f"batch_{session_id}_{filename}")
                file.save(file_path)
                
                # Process the file
                result = emotion_detector.analyze_emotion(file_path)
                
                # Get recommendations
                recommendations = wellness_recommender.get_recommendations(result['emotions'])
                
                # Save to history
                try:
                    history_data = {
                        'emotions': result['emotions'],
                        'dominant_emotion': result.get('dominant_emotion', 'Neutral'),
                        'confidence': result['confidence'],
                        'source': 'batch',
                        'timestamp': int(time.time() * 1000),
                        'filename': filename
                    }
                    
                    if 'emotion_history' not in session:
                        session['emotion_history'] = []
                    
                    session['emotion_history'].append(history_data)
                    
                    if len(session['emotion_history']) > 100:
                        session['emotion_history'] = session['emotion_history'][-100:]
                        
                except Exception as e:
                    print(f"Warning: Could not save to emotion history: {str(e)}")
                
                # Clean up file
                os.remove(file_path)
                
                results.append({
                    'filename': filename,
                    'success': True,
                    'emotions': result['emotions'],
                    'confidence': result['confidence'],
                    'dominant_emotion': result.get('dominant_emotion', 'Neutral'),
                    'recommendations': recommendations,
                    'face_detected': result.get('face_detected', False)
                })
                
                processed_count += 1
                
            except Exception as e:
                errors.append(f"File {i+1} ({file.filename}): {str(e)}")
                # Clean up file if it exists
                if 'file_path' in locals() and os.path.exists(file_path):
                    os.remove(file_path)
        
        return jsonify({
            'success': True,
            'processed_count': processed_count,
            'total_files': len(files),
            'results': results,
            'errors': errors,
            'batch_id': str(uuid.uuid4())
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/performance')
def get_performance_stats():
    """Get performance statistics for emotion detection"""
    try:
        stats = emotion_detector.get_performance_stats()
        return jsonify({
            'success': True,
            'performance_stats': stats,
            'timestamp': int(time.time() * 1000)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/performance/reset', methods=['POST'])
def reset_performance_stats():
    """Reset performance statistics"""
    try:
        emotion_detector.reset_performance_stats()
        return jsonify({
            'success': True,
            'message': 'Performance statistics reset'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat')
def chat():
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """API endpoint for therapeutic chat"""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'No message provided'}), 400
        
        message = data['message']
        detected_emotions = data.get('detected_emotions')
        
        # Get therapeutic response
        response = therapeutic_chatbot.analyze_message(message, detected_emotions)
        
        # Get session summary
        session_summary = therapeutic_chatbot.get_conversation_summary()
        
        return jsonify({
            'success': True,
            'response': response,
            'detected_emotions': detected_emotions,
            'session_summary': session_summary
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/summary', methods=['GET'])
def get_chat_summary():
    """Get conversation summary"""
    try:
        summary = therapeutic_chatbot.get_conversation_summary()
        return jsonify({
            'success': True,
            'summary': summary
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/clear', methods=['POST'])
def clear_chat():
    """Clear conversation history"""
    try:
        therapeutic_chatbot.clear_conversation()
        return jsonify({
            'success': True,
            'message': 'Conversation cleared'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'service': 'emotion-detection-api'})

if __name__ == '__main__':
    # Clean up temp files on startup
    cleanup_temp_files()
    app.run(debug=True, host='0.0.0.0', port=5000)

