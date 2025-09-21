# Mindful Moments - Emotion Detection for Mental Wellness

A privacy-first, AI-powered emotion detection application designed specifically for Indian youth to support their mental wellness journey. This application analyzes facial expressions from selfies or short videos to provide personalized wellness recommendations.

## 🌟 Features

- **Privacy-First Design**: All processing happens locally on your device
- **Emotion Detection**: Advanced AI models analyze facial expressions
- **Culturally Sensitive**: Recommendations tailored for Indian youth
- **Multiple Formats**: Supports images (JPG, PNG, GIF) and videos (MP4, AVI, MOV)
- **Wellness Resources**: Integrated mental health resources and helplines
- **Responsive Design**: Works on desktop and mobile devices

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd mental-health
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Open your browser**
   Navigate to `http://localhost:5000`

## 📁 Project Structure

```
mental-health/
├── app.py                 # Main Flask application
├── emotion_detector.py    # Emotion detection logic
├── wellness_recommender.py # Wellness recommendations
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── privacy.html
│   └── resources.html
├── static/               # Static assets
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── README.md
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```env
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
MAX_CONTENT_LENGTH=16777216
UPLOAD_FOLDER=temp_uploads
```

### Feature Flags

- `ENABLE_VIDEO_PROCESSING`: Enable/disable video analysis (default: True)
- `ENABLE_ANALYTICS`: Enable/disable analytics (default: False)
- `ENABLE_ERROR_REPORTING`: Enable/disable error reporting (default: False)

## 🧠 How It Works

### Emotion Detection Process

1. **Upload**: User uploads an image or video
2. **Preprocessing**: Image/video is preprocessed for analysis
3. **Face Detection**: AI models detect faces in the media
4. **Emotion Analysis**: Facial expressions are analyzed for emotions
5. **Recommendations**: Personalized wellness suggestions are generated
6. **Cleanup**: All temporary files are immediately deleted

### Supported Emotions

- Happiness
- Sadness
- Anger
- Fear
- Surprise
- Disgust
- Neutral

### AI Models Used

- **FER (Facial Expression Recognition)**: Lightweight, open-source emotion detection
- **MTCNN**: Multi-task CNN for face detection
- **Local Processing**: All models run locally for privacy

## 🛡️ Privacy & Security

### Data Protection

- **Local Processing**: All analysis happens on your device
- **No Data Storage**: Images are never saved or transmitted
- **Temporary Files**: All temporary files are immediately deleted
- **No Tracking**: No user behavior tracking or analytics

### Security Features

- Secure file handling with unique session IDs
- Input validation and sanitization
- File type and size restrictions
- Automatic cleanup of temporary files

## 🎯 Wellness Resources

### Professional Support

- **Vandrevala Foundation**: 1860-2662-345 (24/7)
- **iCall Psychosocial Helpline**: 9152987821
- **Sneha Foundation**: 044-24640050 (24/7)

### Self-Help Categories

- Meditation & Mindfulness
- Physical Wellness
- Social Connection
- Academic Stress Management
- Cultural & Traditional Practices

## 🚀 Deployment

### Local Development

```bash
python app.py
```

### Production Deployment

1. **Set environment variables**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-production-secret-key
   ```

2. **Use a production WSGI server**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## 🧪 Testing

### Run Tests

```bash
python -m pytest tests/
```

### Manual Testing

1. Upload various image formats
2. Test with different facial expressions
3. Verify privacy features (no data persistence)
4. Check responsive design on mobile devices

## 📱 Mobile Support

The application is fully responsive and works on:
- Desktop browsers (Chrome, Firefox, Safari, Edge)
- Mobile browsers (iOS Safari, Chrome Mobile)
- Tablet devices

## 🔍 Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`

2. **File Upload Issues**
   - Check file size (max 16MB)
   - Verify file format is supported
   - Ensure sufficient disk space

3. **Emotion Detection Not Working**
   - Ensure image contains a clear face
   - Check image quality and lighting
   - Try with a different image

### Performance Optimization

- Use images with good lighting and clear faces
- Keep file sizes reasonable (< 5MB recommended)
- Close other applications to free up memory

## 🤝 Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Code Style

- Follow PEP 8 for Python code
- Use meaningful variable names
- Add comments for complex logic
- Maintain privacy-first principles

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

**Important**: This application is not a substitute for professional mental health care. If you're experiencing persistent mental health concerns, please consult with a qualified mental health professional.

## 🆘 Emergency Resources

If you're in crisis, please contact:
- **National Suicide Prevention Helpline**: 1800-273-8255
- **Vandrevala Foundation**: 1860-2662-345
- **Emergency Services**: 100 (Police), 101 (Fire), 102 (Ambulance)

## 📞 Support

For technical support or questions about the application, please create an issue in the repository or contact the development team.

---

**Made with ❤️ for the mental wellness of Indian youth**















