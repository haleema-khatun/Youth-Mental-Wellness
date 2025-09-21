@echo off
echo 🧠 Mindful Moments - Emotion Detection for Mental Wellness
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

REM Check if requirements are installed
echo 📦 Checking dependencies...
python -c "import flask, cv2, numpy, PIL, fer" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Some dependencies are missing. Installing...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Create necessary directories
if not exist "temp_uploads" mkdir temp_uploads
if not exist "logs" mkdir logs

echo ✅ Starting Mindful Moments...
echo 📱 Open your browser to: http://localhost:5000
echo 🔧 Press Ctrl+C to stop the server
echo.

REM Run the application
python run.py

pause















