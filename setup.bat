@echo off
REM 🚀 AI Interview App - Windows Setup Script
REM This script automatically installs all dependencies and sets up the environment

echo 🎯 AI Interview Assessment System - Windows Setup
echo ==============================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found! Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✅ Python found
python --version

REM Create virtual environment
echo 🔧 Creating virtual environment...
python -m venv .venv

REM Activate virtual environment
echo 🔌 Activating virtual environment...
call .venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install Python dependencies
echo 📚 Installing Python packages...
echo This may take several minutes as AI models are downloaded...
pip install -r requirements.txt

REM Verify installation
echo 🔍 Verifying installation...
python -c "import cv2, deepface, mediapipe; print('✅ Core packages imported successfully')" || echo "❌ Some packages failed to import"

echo.
echo 🎉 Installation Complete!
echo ======================================
echo.
echo 🚀 To run the application:
echo 1. Activate virtual environment: .venv\Scripts\activate.bat
echo 2. Run the app: python -m app.main
echo.
echo 📋 First time setup:
echo 1. Grant camera and microphone permissions
echo 2. Add a student using 'Add Student' button  
echo 3. Start interview with 'Start Interview'
echo.
echo 📞 For help: https://github.com/divyanshu5357/interview_ai_app
echo.
pause