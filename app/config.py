import os
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
VIDEO_DIR = DATA_DIR / "videos"
AUDIO_DIR = DATA_DIR / "audio"
TRANSCRIPTS_DIR = DATA_DIR / "transcripts"
REPORTS_DIR = DATA_DIR / "reports"
FACES_DIR = DATA_DIR / "faces"
DB_PATH = DATA_DIR / "interview_ai.db"

# Ensure directories exist
for d in [DATA_DIR, VIDEO_DIR, AUDIO_DIR, TRANSCRIPTS_DIR, REPORTS_DIR, FACES_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# DeepFace model settings
DEEPFACE_MODEL = "Facenet512"  # good balance, 512-d embeddings
DETECTOR_BACKEND = "opencv"

# Recognition thresholds
EMBEDDING_DISTANCE_THRESHOLD = 0.35  # cosine distance threshold
MIN_FRAMES_FOR_RECOGNITION = 5

# Behavior analysis parameters
EYE_CONTACT_YAW_THRESHOLD_DEG = 15.0
EYE_CONTACT_PITCH_THRESHOLD_DEG = 12.0
BLINK_EAR_THRESHOLD = 0.21
BLINK_MIN_INTERVAL_SEC = 2.0
ATTENTION_OUT_OF_FRAME_MAX_SEC = 3.0
EMOTION_ANALYZE_INTERVAL = 30  # frames

# Cheating detection
CHEAT_LOOK_DOWN_PITCH_DEG = 20.0
CHEAT_LOOK_SIDE_YAW_DEG = 25.0
WARNINGS_LIMIT = 10
WARNING_COOLDOWN_FRAMES = 15

# Vosk offline STT model path (download and set this path for full offline STT)
VOSK_MODEL_PATH = os.environ.get("VOSK_MODEL_PATH", str(ROOT / "vosk-model-small-en-us"))
SAMPLE_RATE = 16000

# Weights for scoring
WEIGHTS = {
    "eye_contact": 0.25,
    "emotions": 0.15,
    "speech_pace": 0.20,
    "speech_clarity": 0.20,
    "attention": 0.10,
    "cheating": 0.10,
}

# Default questions (Multiple Choice)
# Each question is a dict with keys: text, options (list of 4 strings labeled A-D), correct ("A"|"B"|"C"|"D")
DEFAULT_QUESTIONS = [
    {
        "text": "What is the correct file extension for Python files?",
        "options": ["A) .pyt", "B) .pt", "C) .py", "D) .python"],
        "correct": "C",
    },
    {
        "text": "Which of the following is used to display output in Python?",
        "options": ["A) print()", "B) echo()", "C) display()", "D) show()"],
        "correct": "A",
    },
    {
        "text": "What is the correct way to create a variable with the numeric value 5?",
        "options": ["A) x = 5", "B) int x = 5", "C) num = int(5)", "D) Both A and C"],
        "correct": "D",
    },
    {
        "text": "Which operator is used for exponentiation in Python?",
        "options": ["A) ^", "B) **", "C) *", "D) //"],
        "correct": "B",
    },
]
