#!/bin/bash

# 🚀 AI Interview App - Quick Setup Script
# This script automatically installs all dependencies and sets up the environment

echo "🎯 AI Interview Assessment System - Quick Setup"
echo "=============================================="

# Function to detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        echo "windows"
    else
        echo "unknown"
    fi
}

OS=$(detect_os)
echo "🖥️  Detected OS: $OS"

# Check Python version
echo "🐍 Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "❌ Python not found! Please install Python 3.8+ first."
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2)
echo "✅ Found Python $PYTHON_VERSION"

# Install system dependencies based on OS
echo "📦 Installing system dependencies..."

if [ "$OS" = "linux" ]; then
    echo "🐧 Installing Linux dependencies..."
    sudo apt update
    sudo apt install -y python3-pip python3-dev python3-venv
    sudo apt install -y portaudio19-dev python3-pyaudio
    sudo apt install -y ffmpeg libsm6 libxext6 libxrender-dev libglib2.0-0
    sudo apt install -y cmake build-essential
elif [ "$OS" = "macos" ]; then
    echo "🍎 Installing macOS dependencies..."
    if ! command -v brew &> /dev/null; then
        echo "Installing Homebrew..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    fi
    brew install portaudio ffmpeg
fi

# Create virtual environment
echo "🔧 Creating virtual environment..."
$PYTHON_CMD -m venv .venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
if [ "$OS" = "windows" ]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install Python dependencies
echo "📚 Installing Python packages..."
echo "This may take several minutes as AI models are downloaded..."

pip install -r requirements.txt

# Verify installation
echo "🔍 Verifying installation..."
python -c "import cv2, deepface, mediapipe; print('✅ Core packages imported successfully')" || echo "❌ Some packages failed to import"

echo ""
echo "🎉 Installation Complete!"
echo "======================================"
echo ""
echo "🚀 To run the application:"
echo "1. Activate virtual environment:"
if [ "$OS" = "windows" ]; then
    echo "   .venv\\Scripts\\activate"
else
    echo "   source .venv/bin/activate"
fi
echo "2. Run the app:"
echo "   python -m app.main"
echo ""
echo "📋 First time setup:"
echo "1. Grant camera and microphone permissions"
echo "2. Add a student using 'Add Student' button"
echo "3. Start interview with 'Start Interview'"
echo ""
echo "📞 For help: https://github.com/divyanshu5357/interview_ai_app"