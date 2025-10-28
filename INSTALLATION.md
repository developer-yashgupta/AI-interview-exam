# 🚀 Complete Installation Guide for AI Interview Assessment System

## 📋 System Requirements

### Minimum Requirements
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **Hardware**: Webcam and microphone
- **OS**: Windows 10+, macOS 10.15+, or Ubuntu 18.04+

## 🛠️ Step-by-Step Installation

### 1. **Clone the Repository**
```bash
git clone https://github.com/divyanshu5357/interview_ai_app.git
cd interview_ai_app
```

### 2. **Create Virtual Environment**

#### On Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```

#### On macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. **Install System Dependencies**

#### On Windows:
```bash
# Install Visual C++ Build Tools (required for some packages)
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Install dependencies via pip
pip install --upgrade pip setuptools wheel
```

#### On macOS:
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install system dependencies
brew install portaudio ffmpeg
pip install --upgrade pip setuptools wheel
```

#### On Ubuntu/Debian Linux:
```bash
# Update package list
sudo apt update

# Install system dependencies
sudo apt install -y python3-pip python3-dev python3-venv
sudo apt install -y portaudio19-dev python3-pyaudio
sudo apt install -y ffmpeg libsm6 libxext6 libxrender-dev libglib2.0-0
sudo apt install -y cmake build-essential

# Install pip and upgrade
pip3 install --upgrade pip setuptools wheel
```

### 4. **Install Python Dependencies**

#### All Platforms:
```bash
pip install -r requirements.txt
```

#### If you encounter issues, install packages individually:
```bash
# Core Computer Vision & AI
pip install opencv-python==4.8.1.78
pip install deepface==0.0.79
pip install mediapipe==0.10.7

# Audio Processing
pip install SpeechRecognition==3.10.0
pip install PyAudio==0.2.11
pip install pyttsx3==2.90
pip install sounddevice==0.4.6
pip install soundfile==0.12.1
pip install vosk==0.3.45

# Image & Document Processing
pip install numpy==1.24.3
pip install Pillow==10.0.1
pip install reportlab==4.0.4

# Compatibility
pip install protobuf==3.20.3
```

## 🔧 Troubleshooting Common Installation Issues

### **PyAudio Installation Issues**

#### Windows:
```bash
# If PyAudio fails, try pre-compiled wheel
pip install pipwin
pipwin install pyaudio
```

#### macOS:
```bash
# If PyAudio fails
brew install portaudio
pip install pyaudio
```

#### Linux:
```bash
# If PyAudio fails
sudo apt-get install portaudio19-dev python3-pyaudio
pip install pyaudio
```

### **OpenCV Issues**
```bash
# If OpenCV fails to import
pip uninstall opencv-python
pip install opencv-python-headless==4.8.1.78
```

### **MediaPipe Issues**
```bash
# For older systems
pip install mediapipe==0.9.3.0
```

### **DeepFace Model Download Issues**
```bash
# Models will auto-download on first run, ensure internet connection
# Models are stored in: ~/.deepface/weights/
```

## 🚀 **Complete One-Command Installation**

### **For Windows:**
```powershell
# PowerShell (Run as Administrator)
git clone https://github.com/divyanshu5357/interview_ai_app.git && cd interview_ai_app && python -m venv .venv && .venv\Scripts\activate && pip install --upgrade pip && pip install -r requirements.txt
```

### **For macOS:**
```bash
# Terminal
git clone https://github.com/divyanshu5357/interview_ai_app.git && cd interview_ai_app && python3 -m venv .venv && source .venv/bin/activate && brew install portaudio ffmpeg && pip install --upgrade pip && pip install -r requirements.txt
```

### **For Ubuntu/Linux:**
```bash
# Terminal
sudo apt update && sudo apt install -y python3-pip python3-dev python3-venv portaudio19-dev python3-pyaudio ffmpeg libsm6 libxext6 && git clone https://github.com/divyanshu5357/interview_ai_app.git && cd interview_ai_app && python3 -m venv .venv && source .venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt
```

## ▶️ **Running the Application**

### After Installation:
```bash
# Activate virtual environment (if not already active)
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# Run the application
python -m app.main
```

## 📦 **Package Versions (Tested & Working)**
```
opencv-python==4.8.1.78
deepface==0.0.79
mediapipe==0.10.7
SpeechRecognition==3.10.0
PyAudio==0.2.11
pyttsx3==2.90
numpy==1.24.3
Pillow==10.0.1
reportlab==4.0.4
vosk==0.3.45
sounddevice==0.4.6
soundfile==0.12.1
protobuf==3.20.3
```

## 🐛 **Common Runtime Issues & Solutions**

### **Camera Not Working:**
```bash
# Check camera permissions in system settings
# Windows: Settings > Privacy > Camera
# macOS: System Preferences > Security & Privacy > Camera
# Linux: Ensure user is in video group: sudo usermod -a -G video $USER
```

### **Audio Issues:**
```bash
# Check microphone permissions
# Test audio: python -c "import pyaudio; print('Audio OK')"
```

### **Face Recognition Issues:**
```bash
# Clear DeepFace cache if models are corrupted
rm -rf ~/.deepface/weights/
# Models will re-download on next run
```

### **Memory Issues:**
```bash
# For low-memory systems, reduce video quality in app/config.py
# Set: CAP_PROP_FRAME_WIDTH = 320, CAP_PROP_FRAME_HEIGHT = 240
```

## 🎯 **First Run Setup**

1. **Start the application**: `python -m app.main`
2. **Add a student**: Click "Add Student" to register with face data
3. **Test interview**: Click "Start Interview" to begin assessment
4. **Check permissions**: Ensure camera/microphone access granted

## 📞 **Support**

If you encounter issues:
1. Check the troubleshooting section above
2. Ensure all system dependencies are installed
3. Try running with `python -v -m app.main` for verbose output
4. Check GitHub issues: https://github.com/divyanshu5357/interview_ai_app/issues

---

**✅ Ready to run AI-powered interviews with face recognition and proctoring!**