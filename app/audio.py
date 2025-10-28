from __future__ import annotations

import json
import queue
import threading
import time
from pathlib import Path
from typing import Optional

import numpy as np

try:
    import sounddevice as sd  # preferred for portability
    import soundfile as sf
    HAS_SOUNDDEVICE = True
except Exception:  # pragma: no cover - optional
    HAS_SOUNDDEVICE = False

try:
    import pyttsx3
    HAS_PYTTSX3 = True
except Exception:  # pragma: no cover
    HAS_PYTTSX3 = False

try:
    from vosk import Model, KaldiRecognizer  # offline STT
    HAS_VOSK = True
except Exception:  # pragma: no cover
    HAS_VOSK = False

from .config import AUDIO_DIR, SAMPLE_RATE, VOSK_MODEL_PATH


class TTS:
    def __init__(self):
        self.engine = pyttsx3.init() if HAS_PYTTSX3 else None
        if self.engine:
            # slower rate improves clarity
            rate = self.engine.getProperty('rate')
            self.engine.setProperty('rate', int(rate * 0.9))

    def speak(self, text: str):
        if not self.engine:
            return
        self.engine.say(text)
        self.engine.runAndWait()


class AudioRecorder:
    """Records mic audio to WAV using sounddevice, fallback to no-op if unavailable."""

    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate
        self._q: "queue.Queue[np.ndarray]" = queue.Queue()
        self._frames: list[np.ndarray] = []
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._file_path: Optional[Path] = None

    def start(self, out_path: Path):
        self._file_path = out_path
        self._frames = []
        self._running = True
        if not HAS_SOUNDDEVICE:
            return

        def _callback(indata, frames, time_info, status):  # noqa: ARG001
            if self._running:
                self._q.put(indata.copy())

        self._stream = sd.InputStream(samplerate=self.sample_rate, channels=1, callback=_callback)
        self._stream.start()

        def _collector():
            while self._running:
                try:
                    data = self._q.get(timeout=0.3)
                    self._frames.append(data)
                except queue.Empty:
                    pass
        self._thread = threading.Thread(target=_collector, daemon=True)
        self._thread.start()

    def stop(self) -> Optional[Path]:
        self._running = False
        if HAS_SOUNDDEVICE:
            try:
                self._stream.stop(); self._stream.close()
            except Exception:
                pass
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

        if not self._file_path:
            return None
        if self._frames and HAS_SOUNDDEVICE:
            audio = np.concatenate(self._frames, axis=0)
            AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            sf.write(str(self._file_path), audio, self.sample_rate)
            return self._file_path
        return None


class OfflineSTT:
    """Streaming offline speech-to-text using Vosk if model exists; else returns empty transcripts."""

    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate
        self.model_path = Path(VOSK_MODEL_PATH)
        self.model: Optional[Model] = None
        self.recognizer: Optional[KaldiRecognizer] = None
        self._stream = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self.transcript: list[str] = []

    def available(self) -> bool:
        return HAS_VOSK and self.model_path.exists()

    def start(self):
        if not self.available():
            return
        if not HAS_SOUNDDEVICE:
            return
        self.model = Model(str(self.model_path))
        self.recognizer = KaldiRecognizer(self.model, self.sample_rate)
        self.recognizer.SetWords(True)
        self.transcript = []
        self._running = True

        def _callback(indata, frames, time_info, status):  # noqa: ARG001
            if not self._running or not self.recognizer:
                return
            data = indata.tobytes()
            if self.recognizer.AcceptWaveform(data):
                res = json.loads(self.recognizer.Result())
                if res.get("text"):
                    self.transcript.append(res["text"])
            else:
                # partial results are ignored or could be displayed live
                pass

        self._stream = sd.InputStream(samplerate=self.sample_rate, channels=1, dtype='int16', callback=_callback)
        self._stream.start()

    def stop(self) -> str:
        if self._running and self._stream is not None:
            try:
                self._stream.stop(); self._stream.close()
            except Exception:
                pass
        self._running = False
        if self.recognizer:
            try:
                res = json.loads(self.recognizer.FinalResult())
                if res.get("text"):
                    self.transcript.append(res["text"])
            except Exception:
                pass
        return " ".join(self.transcript).strip()
