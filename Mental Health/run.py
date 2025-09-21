#!/usr/bin/env python3
"""
Mindful Moments - Emotion Detection Application
Main entry point for running the application
"""

import os
import sys
import logging
from app import app, cleanup_temp_files
from config import config

def setup_logging():
    """Setup logging configuration"""
    log_level = getattr(logging, config['default'].LOG_LEVEL.upper(), logging.INFO)
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(config['default'].LOG_FILE),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Reduce noise from third-party libraries
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('tensorflow').setLevel(logging.WARNING)
    logging.getLogger('cv2').setLevel(logging.WARNING)

def check_dependencies():
    """Check if all required dependencies are available"""
    required_packages = [
        'flask', 'opencv-python', 'tensorflow', 'numpy', 
        'pillow', 'fer', 'deepface', 'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n📦 Install missing packages with:")
        print("   pip install -r requirements.txt")
        return False
    
    return True

def check_system_requirements():
    """Check system requirements"""
    print("🔍 Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Check available memory (approximate)
    try:
        import psutil
        memory = psutil.virtual_memory()
        if memory.total < 2 * 1024 * 1024 * 1024:  # 2GB
            print("⚠️  Warning: Less than 2GB RAM available. Performance may be affected.")
        else:
            print(f"✅ Available memory: {memory.total // (1024**3)}GB")
    except ImportError:
        print("ℹ️  psutil not available - cannot check memory")
    
    return True

def main():
    """Main application entry point"""
    print("🧠 Mindful Moments - Emotion Detection for Mental Wellness")
    print("=" * 60)
    
    # Check system requirements
    if not check_system_requirements():
        sys.exit(1)
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    
    print("✅ All dependencies available")
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Clean up any existing temp files
        cleanup_temp_files()
        logger.info("Cleaned up temporary files")
        
        # Get configuration
        env = os.environ.get('FLASK_ENV', 'development')
        app.config.from_object(config[env])
        
        logger.info(f"Starting application in {env} mode")
        logger.info(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
        logger.info(f"Max file size: {app.config['MAX_CONTENT_LENGTH'] // (1024*1024)}MB")
        
        # Start the application
        print(f"\n🚀 Starting Mindful Moments...")
        print(f"📱 Open your browser to: http://localhost:5000")
        print(f"🔧 Environment: {env}")
        print(f"📁 Upload folder: {app.config['UPLOAD_FOLDER']}")
        print("\n" + "=" * 60)
        print("Press Ctrl+C to stop the server")
        print("=" * 60)
        
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=(env == 'development'),
            threaded=True
        )
        
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down Mindful Moments...")
        cleanup_temp_files()
        logger.info("Application shutdown complete")
        
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        print(f"\n❌ Error starting application: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()















