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

## Offline Notes

- DeepFace will download model weights on first use; ensure one-time internet access to cache the models under ~/.deepface/weights.
- Offline STT uses Vosk. You must download a Vosk model (e.g., "vosk-model-small-en-us-0.15") and set the model path in `app/config.py` (VOSK_MODEL_PATH). See https://alphacephei.com/vosk/models.
- If Vosk model is not available, the app will still run but transcripts may be empty or rely on online engines if available.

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
