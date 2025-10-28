# Interview AI App (Offline)

An offline video interview system with automatic face-based student authentication, behavior analysis, cheating detection, and PDF report generation.

Works on macOS and Windows, using Tkinter UI and the following core libraries: OpenCV, DeepFace, MediaPipe, SpeechRecognition/PyAudio (with offline Vosk fallback), pyttsx3, numpy, pillow, sqlite3, and reportlab.

## Features

- Automatic face authentication (no ID typing). Shows Name, Roll No, Branch.
- Video interview UI (Tkinter), TTS questions, speech answers, per-question timer.
- Saves video, audio, and transcript per session.
- Behavior analysis: eye contact %, emotions (DeepFace), speech pace/WPM and filler words, attention monitoring.
- Cheating detection: looks down/sideways, warnings with beeps, auto-disqualify after 5 warnings.
- Anti-spoofing: blink and natural head movement checks.
- Offline-capable: prefers offline TTS (pyttsx3) and offline STT (Vosk). DeepFace and MediaPipe operate offline after initial model/weights are present locally.
- SQLite storage for students, embeddings, sessions, and reports.
- PDF report export and database storage.
- Migration script to add/update student faces and embeddings.

## Quick Start

1) Create a virtual environment and install dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2) Initialize database and run the app.

```bash
python -m app.main
```

3) Optional: Run the migration script to add student faces from a folder.

```bash
python -m migration.migrate_students --dataset ./students_dataset
```

Dataset layout example:

```
students_dataset/
  21CS101_AnitaSharma_CSE/
    img1.jpg
    img2.jpg
  21CS102_RaviVerma_IT/
    1.png
    2.png
```

Folder name format: <RollNo>_<Name>_<Branch>

# 🎯 AI-Powered Interview Assessment System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.0+-green.svg)](https://opencv.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An intelligent interview assessment system that combines computer vision, speech analysis, and behavioral monitoring to conduct automated interviews with real-time proctoring capabilities.

## 🌟 Features

### 🎥 **Face Recognition & Authentication**
- Secure face-based login system using DeepFace
- Real-time face detection and verification
- Student enrollment with facial biometrics

### 🎤 **Audio & Speech Analysis**
- Real-time audio recording during interviews
- Offline speech-to-text transcription
- Speech pattern analysis (WPM, filler words)
- Text-to-speech question delivery

### 🔍 **Intelligent Proctoring**
- **Phone Detection**: Advanced computer vision to detect mobile devices
- **Behavior Analysis**: Eye contact monitoring, attention tracking
- **Cheating Prevention**: Real-time violation warnings
- **Adaptive Monitoring**: Cooldown systems to prevent false positives

### 📝 **MCQ Assessment**
- 4 predefined multiple-choice questions
- 10-second timer per question with auto-advance
- Real-time answer tracking
- Comprehensive scoring system

### 📊 **Results & Reporting**
- Detailed score breakdown with question-wise analysis
- PDF report generation with behavioral metrics
- Database storage of interview sessions
- Performance analytics dashboard

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- Webcam for face recognition and monitoring
- Microphone for audio recording

### Setup Steps

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/interview-ai-app.git
cd interview-ai-app
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python -m app.main
```

## 🚀 Usage

### 1. **Add Students**
- Click "Add Student" from the home screen
- Fill in student details (Name, Roll Number, Branch)
- Capture facial biometric data for authentication

### 2. **Start Interview**
- Click "Start Interview"
- Face authentication will verify student identity
- Interview begins automatically with 3-second countdown

### 3. **Interview Process**
- 4 MCQ questions, 10 seconds each (40 seconds total)
- Questions auto-advance when timer expires
- Real-time proctoring monitors for violations
- Can finish early using "Finish Test" button

### 4. **View Results**
- Automatic results display at completion
- Score breakdown with correct/incorrect answers
- Behavioral analysis and violation count
- PDF report generation

## 📁 Project Structure

```
interview-ai-app/
├── app/
│   ├── __init__.py
│   ├── main.py              # Application entry point
│   ├── authentication.py   # Face recognition & login
│   ├── interview.py         # Main interview interface
│   ├── behavior.py          # Behavioral analysis
│   ├── cheating.py          # Proctoring & violation detection
│   ├── audio.py            # Audio recording & processing
│   ├── video.py            # Video recording utilities
│   ├── models.py           # Data models
│   ├── database.py         # Database operations
│   ├── report.py           # PDF report generation
│   └── config.py           # Configuration settings
├── data/
│   ├── audio/              # Audio recordings
│   ├── videos/             # Video recordings
│   ├── faces/              # Face recognition data
│   ├── transcripts/        # Speech transcriptions
│   └── reports/            # Generated PDF reports
├── migration/
│   └── migrate_students.py # Database migration script
├── requirements.txt        # Python dependencies
└── add_test_student.py    # Utility to add test students
```

## 🔧 Configuration

### Key Settings (app/config.py)
- `QUESTION_TIME_SEC = 10`: Timer per question
- `WARNINGS_LIMIT = 10`: Maximum violations before disqualification
- `DEEPFACE_MODEL = "Facenet512"`: Face recognition model
- `EMBEDDING_DISTANCE_THRESHOLD = 0.35`: Face matching sensitivity

### Interview Questions
Located in `app/config.py` - easily customizable MCQ questions with options and correct answers.

## 🎯 Core Technologies

- **Computer Vision**: OpenCV for video processing and object detection
- **Face Recognition**: DeepFace with FaceNet512 model
- **Speech Processing**: Offline STT and TTS capabilities
- **GUI Framework**: Tkinter with modern styling
- **Database**: SQLite for data persistence
- **PDF Generation**: Custom reporting system
- **Machine Learning**: MediaPipe for facial landmark detection

## 📊 Proctoring Features

### Phone Detection Algorithm
- HSV color space analysis for dark object detection
- Lower-third frame focus (where phones are typically held)
- Configurable sensitivity thresholds
- Cooldown system to prevent spam warnings

### Behavioral Monitoring
- Eye contact percentage tracking
- Attention level analysis
- Blink pattern monitoring
- Head pose estimation

## 🔒 Security Features

- Biometric authentication using facial recognition
- Session-based access control
- Violation tracking and automatic disqualification
- Secure data storage with encrypted face embeddings

## 🚨 System Requirements

### Minimum Requirements
- Python 3.8+
- 4GB RAM
- Webcam (720p recommended)
- Microphone
- 1GB free disk space

### Recommended Requirements
- Python 3.10+
- 8GB RAM
- HD Webcam (1080p)
- Quality microphone
- SSD storage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Troubleshooting

### Common Issues

**Camera not working:**
- Ensure no other applications are using the camera
- Check camera permissions in system settings
- Try restarting the application

**Face recognition fails:**
- Ensure good lighting conditions
- Position face clearly in camera view
- Re-enroll student if recognition consistently fails

**Audio issues:**
- Check microphone permissions
- Verify microphone is not muted
- Test audio recording outside the application

**Performance issues:**
- Close unnecessary applications
- Ensure adequate RAM availability
- Consider lowering video quality settings

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review configuration settings

## 🎉 Acknowledgments

- OpenCV community for computer vision tools
- DeepFace library for face recognition capabilities
- MediaPipe for facial landmark detection
- Python community for excellent libraries

---

**Made with ❤️ for automated interview assessment**

## Files and Modules

- `app/main.py` - Entry point to launch Tkinter UI.
- `app/interview.py` - The interview workflow and UI.
- `app/authentication.py` - Face detection/recognition and enrollment.
- `app/behavior.py` - Eye contact, blink, head pose, emotions, and attention metrics.
- `app/cheating.py` - Cheating detection and warnings/disqualification.
- `app/audio.py` - TTS (pyttsx3), audio recording, and offline STT (Vosk).
- `app/video.py` - Camera preview and video recording utilities.
- `app/report.py` - Weighted scoring and PDF generation.
- `app/database.py` - SQLite models and queries.
- `app/models.py` - Dataclasses for Student, Session, and Metrics.
- `app/config.py` - Paths, thresholds, and weights.
- `migration/migrate_students.py` - Import script to add students and embeddings.

## Troubleshooting

- On macOS, `PyAudio` may require installing portaudio: `brew install portaudio` then `pip install pyaudio`.
- OpenCV may not write MP4 without ffmpeg; this app writes AVI (MJPG) by default for portability.
- If DeepFace analyze is slow, increase the `EMOTION_ANALYZE_INTERVAL` in `config.py`.
- If you get camera access errors on macOS, grant Terminal/VS Code camera/microphone permissions in System Settings.

## License

This project is provided as-is for educational purposes.
