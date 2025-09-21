#!/usr/bin/env python3
"""
Setup script for Mindful Moments application
"""

import os
import sys
import subprocess
import platform

def print_banner():
    """Print application banner"""
    print("🧠 Mindful Moments - Emotion Detection for Mental Wellness")
    print("=" * 60)
    print("A privacy-first AI application for Indian youth")
    print("=" * 60)

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        # Upgrade pip first
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        
        # Install requirements
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        
        print("✅ Dependencies installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        'temp_uploads',
        'logs',
        'static/css',
        'static/js',
        'templates'
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
            print(f"   Created: {directory}")
        else:
            print(f"   Exists: {directory}")
    
    print("✅ Directories created")

def create_env_file():
    """Create .env file if it doesn't exist"""
    print("\n⚙️  Setting up configuration...")
    
    env_file = '.env'
    if not os.path.exists(env_file):
        env_content = """# Mindful Moments Configuration
SECRET_KEY=dev-secret-key-change-in-production
FLASK_ENV=development
FLASK_DEBUG=True
MAX_CONTENT_LENGTH=16777216
UPLOAD_FOLDER=temp_uploads
SESSION_COOKIE_SECURE=False
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
ENABLE_VIDEO_PROCESSING=True
ENABLE_ANALYTICS=False
ENABLE_ERROR_REPORTING=False
"""
        with open(env_file, 'w') as f:
            f.write(env_content)
        print(f"   Created: {env_file}")
    else:
        print(f"   Exists: {env_file}")
    
    print("✅ Configuration setup complete")

def test_installation():
    """Test if the installation works"""
    print("\n🧪 Testing installation...")
    
    try:
        # Test imports
        import flask
        import cv2
        import numpy
        import PIL
        from fer import FER
        
        print("✅ All required packages imported successfully")
        
        # Test basic functionality
        from emotion_detector import EmotionDetector
        from wellness_recommender import WellnessRecommender
        
        detector = EmotionDetector()
        recommender = WellnessRecommender()
        
        print("✅ Core modules loaded successfully")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error testing installation: {e}")
        return False

def print_next_steps():
    """Print next steps for the user"""
    print("\n🚀 Setup Complete! Next Steps:")
    print("=" * 40)
    print("1. Run the application:")
    print("   python run.py")
    print("   or")
    print("   python app.py")
    print()
    print("2. Open your browser to:")
    print("   http://localhost:5000")
    print()
    print("3. Test the application:")
    print("   python test_app.py")
    print()
    print("4. For production deployment:")
    print("   - Update .env file with production settings")
    print("   - Use gunicorn: gunicorn -w 4 -b 0.0.0.0:5000 app:app")
    print()
    print("📚 Documentation: README.md")
    print("🛡️  Privacy Policy: Available in the application")
    print("=" * 40)

def main():
    """Main setup function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed during dependency installation")
        sys.exit(1)
    
    # Create configuration
    create_env_file()
    
    # Test installation
    if not test_installation():
        print("\n❌ Setup failed during testing")
        sys.exit(1)
    
    # Print next steps
    print_next_steps()
    
    print("\n🎉 Mindful Moments is ready to use!")
    print("   Your privacy-first emotion detection app is now set up.")

if __name__ == '__main__':
    main()















