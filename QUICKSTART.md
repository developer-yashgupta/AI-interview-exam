# ⚡ Quick Start Guide

## 🚀 Super Fast Installation

### **Option 1: Automatic Setup (Recommended)**

#### Windows:
```bash
git clone https://github.com/divyanshu5357/interview_ai_app.git
cd interview_ai_app
setup.bat
```

#### macOS/Linux:
```bash
git clone https://github.com/divyanshu5357/interview_ai_app.git
cd interview_ai_app
./setup.sh
```

### **Option 2: Manual Installation**

1. **Clone & Setup**:
```bash
git clone https://github.com/divyanshu5357/interview_ai_app.git
cd interview_ai_app
python -m venv .venv
```

2. **Activate Environment**:
```bash
# Windows
.venv\Scripts\activate

# macOS/Linux  
source .venv/bin/activate
```

3. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

4. **Run Application**:
```bash
python -m app.main
```

## 📋 **Required Libraries**

```bash
pip install opencv-python==4.8.1.78
pip install deepface==0.0.79
pip install mediapipe==0.10.7
pip install SpeechRecognition==3.10.0
pip install PyAudio==0.2.11
pip install pyttsx3==2.90
pip install numpy==1.24.3
pip install Pillow==10.0.1
pip install reportlab==4.0.4
pip install vosk==0.3.45
pip install sounddevice==0.4.6
pip install soundfile==0.12.1
pip install protobuf==3.20.3
```

## 🎯 **First Run**

1. **Start App**: `python -m app.main`
2. **Add Student**: Click "👤 Add Student"
3. **Take Interview**: Click "🎯 Start Interview"

## 🔧 **System Requirements**

- **Python 3.8+**
- **Webcam** (for face recognition)
- **Microphone** (for audio recording)
- **4GB RAM** minimum
- **Internet** (first run only - downloads AI models)

## 🆘 **Quick Troubleshooting**

### PyAudio Issues:
```bash
# Windows
pip install pipwin && pipwin install pyaudio

# macOS
brew install portaudio && pip install pyaudio

# Linux
sudo apt install portaudio19-dev && pip install pyaudio
```

### Camera Issues:
- Grant camera permissions in system settings
- Ensure no other apps are using the camera

### Missing Dependencies:
```bash
# macOS
brew install portaudio ffmpeg

# Linux
sudo apt install portaudio19-dev ffmpeg libsm6 libxext6
```

## 📞 **Need Help?**
- 📖 Full guide: [INSTALLATION.md](INSTALLATION.md)
- 🐛 Issues: [GitHub Issues](https://github.com/divyanshu5357/interview_ai_app/issues)
- 📚 Documentation: [README.md](README.md)

---
**⚡ Get started in under 5 minutes!**