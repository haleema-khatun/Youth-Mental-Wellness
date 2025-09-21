# Mindful Moments API Documentation

## Overview
The Mindful Moments API provides emotion detection and mental wellness support services using advanced AI models including DeepFace, FER, and HuggingFace. The API is designed to be privacy-first, processing all data locally without storing personal information.

## Base URL
```
http://localhost:5000
```

## Authentication
Currently, the API does not require authentication. In production, implement proper authentication mechanisms.

## Endpoints

### 1. Health Check
**GET** `/health`

Check the health status of the API service.

**Response:**
```json
{
  "status": "healthy",
  "service": "emotion-detection-api"
}
```

### 2. Single File Upload
**POST** `/upload`

Upload a single image or video file for emotion analysis.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field containing the image/video

**Supported Formats:**
- Images: JPG, PNG, GIF
- Videos: MP4, AVI, MOV
- Maximum file size: 16MB

**Response:**
```json
{
  "success": true,
  "emotions": {
    "Happiness": 0.75,
    "Sadness": 0.15,
    "Anger": 0.05,
    "Fear": 0.02,
    "Surprise": 0.02,
    "Disgust": 0.01,
    "Neutral": 0.0
  },
  "confidence": 0.75,
  "dominant_emotion": "Happiness",
  "recommendations": {
    "dominant_emotion": "Happiness",
    "confidence_level": "High",
    "immediate_actions": [
      "Share your positive feelings with others",
      "Engage in activities that bring you joy"
    ],
    "long_term_suggestions": [
      "Practice gratitude and appreciation",
      "Help others to maintain positive feelings"
    ],
    "resources": [
      "Try 5-minute breathing exercises",
      "Take a 10-minute walk outside"
    ],
    "cultural_considerations": [
      "Practice yoga and pranayama (breathing exercises)",
      "Try Ayurvedic relaxation techniques"
    ]
  },
  "session_id": "uuid-string"
}
```

### 3. Real-time Frame Analysis
**POST** `/analyze_frame`

Analyze emotion from a base64 encoded image frame (for real-time analysis).

**Request:**
```json
{
  "frame": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQ..."
}
```

**Response:**
```json
{
  "success": true,
  "emotions": {
    "Happiness": 0.65,
    "Sadness": 0.20,
    "Neutral": 0.15
  },
  "confidence": 0.65,
  "dominant_emotion": "Happiness",
  "face_detected": true
}
```

### 4. Batch Upload
**POST** `/batch_upload`

Upload multiple files for batch emotion analysis.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Form data with multiple `files` fields
- Maximum files: 10 per batch

**Response:**
```json
{
  "success": true,
  "processed_count": 8,
  "total_files": 10,
  "results": [
    {
      "filename": "image1.jpg",
      "success": true,
      "emotions": {
        "Happiness": 0.80,
        "Neutral": 0.20
      },
      "confidence": 0.80,
      "dominant_emotion": "Happiness",
      "recommendations": { /* ... */ },
      "face_detected": true
    }
  ],
  "errors": [
    "File 2 (image2.jpg): No face detected",
    "File 5 (video1.mp4): Invalid file format"
  ],
  "batch_id": "uuid-string"
}
```

### 5. Emotion History API

#### Get Emotion History
**GET** `/api/emotion_history`

Retrieve stored emotion analysis history.

**Query Parameters:**
- `start_date` (optional): Unix timestamp in milliseconds
- `end_date` (optional): Unix timestamp in milliseconds

**Response:**
```json
{
  "success": true,
  "history": [
    {
      "timestamp": 1703123456789,
      "emotions": {
        "Happiness": 0.75,
        "Neutral": 0.25
      },
      "dominant_emotion": "Happiness",
      "confidence": 0.75,
      "source": "upload"
    }
  ],
  "total_entries": 15
}
```

#### Store Emotion Data
**POST** `/api/emotion_history`

Store emotion analysis data in history.

**Request:**
```json
{
  "emotions": {
    "Happiness": 0.75,
    "Neutral": 0.25
  },
  "dominant_emotion": "Happiness",
  "confidence": 0.75,
  "source": "upload",
  "timestamp": 1703123456789
}
```

**Response:**
```json
{
  "success": true,
  "entry_id": 14
}
```

#### Clear Emotion History
**DELETE** `/api/emotion_history`

Clear all stored emotion history.

**Response:**
```json
{
  "success": true,
  "message": "Emotion history cleared"
}
```

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "error": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes:**
- `200`: Success
- `400`: Bad Request (invalid input)
- `500`: Internal Server Error

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `EMOTION_BACKEND` | Emotion detection backend (`deepface`, `fer`, `huggingface`) | `deepface` |
| `USE_ENSEMBLE` | Enable ensemble emotion detection | `false` |
| `HUGGINGFACE_API_KEY` | HuggingFace API key for cloud inference | - |
| `HUGGINGFACE_MODEL_URL` | HuggingFace model endpoint URL | - |
| `MAX_FILE_SIZE` | Maximum file size in bytes | `16777216` (16MB) |
| `MAX_BATCH_FILES` | Maximum files per batch | `10` |
| `UPLOAD_FOLDER` | Temporary upload directory | `temp_uploads` |
| `SECRET_KEY` | Flask secret key for sessions | `your-secret-key-here` |

### Model Configuration

The system supports multiple emotion detection backends:

1. **DeepFace** (Default)
   - Models: `emotion`, `facial_expression_recognition`
   - Backends: `opencv`, `retinaface`, `mtcnn`
   - Automatic fallback between models

2. **FER (Facial Expression Recognition)**
   - Lightweight and fast
   - Good for real-time analysis
   - Uses MTCNN for face detection

3. **HuggingFace** (Optional)
   - Cloud-based inference
   - Requires API key and model URL
   - Good for specialized models

4. **Ensemble Mode**
   - Combines multiple models for better accuracy
   - Weighted averaging of results
   - Enable with `USE_ENSEMBLE=true`

## Rate Limiting

Currently, no rate limiting is implemented. In production, implement appropriate rate limiting based on your requirements.

## Privacy and Security

- All files are processed locally and immediately deleted
- No personal data is stored permanently
- Session-based emotion history (cleared on browser close)
- HTTPS recommended for production

## Performance Considerations

- DeepFace models are loaded on first use (cold start delay)
- Real-time analysis processes frames every 1 second
- Batch processing handles up to 10 files sequentially
- Consider implementing caching for frequently used models

## Example Usage

### Python Client Example

```python
import requests
import base64

# Single file upload
with open('image.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:5000/upload', files=files)
    result = response.json()
    print(f"Dominant emotion: {result['dominant_emotion']}")

# Real-time frame analysis
with open('frame.jpg', 'rb') as f:
    frame_data = base64.b64encode(f.read()).decode()
    response = requests.post('http://localhost:5000/analyze_frame', 
                           json={'frame': f'data:image/jpeg;base64,{frame_data}'})
    result = response.json()
    print(f"Face detected: {result['face_detected']}")

# Batch upload
files = [('files', open('image1.jpg', 'rb')), 
         ('files', open('image2.jpg', 'rb'))]
response = requests.post('http://localhost:5000/batch_upload', files=files)
result = response.json()
print(f"Processed {result['processed_count']} files")
```

### JavaScript Client Example

```javascript
// Single file upload
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('/upload', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => {
    console.log('Emotions:', data.emotions);
    console.log('Recommendations:', data.recommendations);
});

// Real-time analysis
const canvas = document.getElementById('canvas');
const frameData = canvas.toDataURL('image/jpeg', 0.8);

fetch('/analyze_frame', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({ frame: frameData })
})
.then(response => response.json())
.then(data => {
    updateEmotionDisplay(data);
});
```

## Troubleshooting

### Common Issues

1. **"No face detected"**
   - Ensure good lighting
   - Face should be clearly visible
   - Try different angles or distances

2. **Low confidence scores**
   - Check image quality
   - Ensure face is not partially obscured
   - Try with different emotion detection backends

3. **Model loading errors**
   - Check internet connection for model downloads
   - Ensure sufficient disk space
   - Verify DeepFace installation

4. **File upload errors**
   - Check file size (max 16MB)
   - Verify file format is supported
   - Ensure proper file permissions

### Debug Mode

Enable debug mode by setting Flask debug mode:
```bash
export FLASK_DEBUG=1
python app.py
```

This will provide detailed error messages and automatic reloading during development.

## Future Enhancements

- Database integration for persistent emotion history
- User authentication and personalization
- Advanced analytics and mood pattern detection
- Mobile app integration
- Real-time collaboration features
- Advanced security and encryption
- Performance optimization and caching

