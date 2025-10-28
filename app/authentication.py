from __future__ import annotations

import time
from dataclasses import asdict
from pathlib import Path
from typing import Callable, Iterable, Optional, Tuple

import cv2
import numpy as np
from deepface import DeepFace

from . import database as db
from .config import (
    DETECTOR_BACKEND,
    DEEPFACE_MODEL,
    EMBEDDING_DISTANCE_THRESHOLD,
    MIN_FRAMES_FOR_RECOGNITION,
    FACES_DIR,
)
from .models import Student


def _represent_image(img_bgr: np.ndarray) -> Optional[np.ndarray]:
    try:
        # DeepFace expects RGB
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        reps = DeepFace.represent(img_rgb, model_name=DEEPFACE_MODEL, detector_backend=DETECTOR_BACKEND, enforce_detection=False)
        if isinstance(reps, list) and reps:
            emb = np.array(reps[0]["embedding"], dtype=float)
            return emb
    except Exception:
        pass
    return None


class FaceAuthenticator:
    def __init__(self, cam_index: int = 0):
        self.cam_index = cam_index

    def enroll_images(self, student: Student, image_paths: Iterable[Path]) -> int:
        count = 0
        for p in image_paths:
            try:
                img = cv2.imread(str(p))
                if img is None:
                    continue
                emb = _represent_image(img)
                if emb is None:
                    continue
                db.add_face_embedding(student.id, emb, str(p))  # type: ignore[arg-type]
                count += 1
            except Exception:
                continue
        return count

    def enroll_frames(self, student: Student, frames_bgr: Iterable[np.ndarray]) -> int:
        """Enroll multiple BGR frames; saves images under FACES_DIR/<roll>/ and stores embeddings."""
        save_root = FACES_DIR / (student.roll or str(student.id))
        save_root.mkdir(parents=True, exist_ok=True)
        count = 0
        ts = int(time.time())
        for idx, frame in enumerate(frames_bgr):
            try:
                emb = _represent_image(frame)
                if emb is None:
                    continue
                out_path = save_root / f"enroll_{ts}_{idx+1}.jpg"
                cv2.imwrite(str(out_path), frame)
                db.add_face_embedding(student.id, emb, str(out_path))  # type: ignore[arg-type]
                count += 1
            except Exception:
                continue
        return count

    def recognize_from_camera(self, update_cb: Optional[Callable[[np.ndarray, Optional[Student], Optional[float]], None]] = None, timeout_sec: int = 15) -> Optional[Student]:
        cap = cv2.VideoCapture(self.cam_index)
        start = time.time()
        best_sid: Optional[int] = None
        agree_frames = 0

        while time.time() - start < timeout_sec:
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.02)
                continue
            emb = _represent_image(frame)
            student: Optional[Student] = None
            dist: Optional[float] = None
            if emb is not None:
                found = db.find_closest_student(emb)
                if found is not None:
                    sid, d = found
                    if d <= EMBEDDING_DISTANCE_THRESHOLD:
                        if best_sid is None or best_sid == sid:
                            agree_frames += 1
                        else:
                            agree_frames = 1
                        best_sid = sid
                        dist = d
                        # fetch student
                        student = self._get_student_by_id(sid)
                        if update_cb:
                            update_cb(frame, student, dist)
                        if agree_frames >= MIN_FRAMES_FOR_RECOGNITION and student is not None:
                            cap.release()
                            return student
            if update_cb and (student is None):
                update_cb(frame, None, None)
        cap.release()
        return None

    @staticmethod
    def _get_student_by_id(student_id: int) -> Optional[Student]:
        # small helper since db has no direct fetch-by-id API yet
        for s in db.list_students():
            if s.id == student_id:
                return s
        return None
