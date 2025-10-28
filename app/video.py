from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Optional

import cv2

from .config import VIDEO_DIR


class VideoRecorder:
    def __init__(self, cam_index: int = 0, width: int = 640, height: int = 480, fps: int = 20):
        self.cam_index = cam_index
        self.width = width
        self.height = height
        self.fps = fps
        self.cap: Optional[cv2.VideoCapture] = None
        self.writer: Optional[cv2.VideoWriter] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self.output_path: Optional[Path] = None

    def start(self, out_path: Path):
        self.output_path = out_path
        self.cap = cv2.VideoCapture(self.cam_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        fourcc = cv2.VideoWriter_fourcc(*"MJPG")
        VIDEO_DIR.mkdir(parents=True, exist_ok=True)
        self.writer = cv2.VideoWriter(str(out_path), fourcc, self.fps, (self.width, self.height))
        self._running = True

        def _loop():
            while self._running and self.cap and self.writer:
                ret, frame = self.cap.read()
                if not ret:
                    time.sleep(0.01)
                    continue
                self.writer.write(frame)
        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop(self) -> Optional[Path]:
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
        if self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
        if self.writer is not None:
            try:
                self.writer.release()
            except Exception:
                pass
        return self.output_path
