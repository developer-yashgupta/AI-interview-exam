from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import cv2
import numpy as np

try:
    import mediapipe as mp
    HAS_MP = True
except Exception:  # pragma: no cover
    HAS_MP = False

from deepface import DeepFace

from .config import (
    EYE_CONTACT_PITCH_THRESHOLD_DEG,
    EYE_CONTACT_YAW_THRESHOLD_DEG,
    BLINK_EAR_THRESHOLD,
    EMOTION_ANALYZE_INTERVAL,
)


def _eye_aspect_ratio(landmarks_2d: np.ndarray, eye_indices: Tuple[int, int, int, int, int, int]) -> float:
    # eye landmarks: (p2, p6, p3, p5, p1, p4) indexes
    p2, p6, p3, p5, p1, p4 = [landmarks_2d[i] for i in eye_indices]
    # vertical distances
    v1 = np.linalg.norm(p2 - p6)
    v2 = np.linalg.norm(p3 - p5)
    # horizontal distance
    h = np.linalg.norm(p1 - p4)
    ear = (v1 + v2) / (2.0 * h + 1e-6)
    return float(ear)


@dataclass
class BehaviorMetrics:
    frames: int = 0
    eye_contact_frames: int = 0
    out_of_frame_frames: int = 0
    blinks: int = 0
    last_blink_state: bool = False
    yaw_deg: float = 0.0
    pitch_deg: float = 0.0
    emotion_dominant: Optional[str] = None
    emotion_scores: Dict[str, float] = None  # type: ignore[assignment]


class BehaviorAnalyzer:
    def __init__(self):
        self.metrics = BehaviorMetrics(emotion_scores={})
        if HAS_MP:
            self.mp_face = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True)
        else:
            self.mp_face = None
        self._frame_index = 0

    def process_frame(self, frame_bgr: np.ndarray) -> BehaviorMetrics:
        self.metrics.frames += 1
        h, w = frame_bgr.shape[:2]
        in_frame = False
        yaw_deg = 0.0
        pitch_deg = 0.0
        blink_now = False

        if self.mp_face is not None:
            rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            res = self.mp_face.process(rgb)
            if res.multi_face_landmarks:
                in_frame = True
                lm = res.multi_face_landmarks[0]
                pts = np.array([(p.x * w, p.y * h) for p in lm.landmark], dtype=np.float32)

                # crude head pose approximation using eyes/nose relation
                left_eye = np.mean(pts[[33, 133]], axis=0)
                right_eye = np.mean(pts[[362, 263]], axis=0)
                nose_tip = pts[1]

                eye_vector = right_eye - left_eye
                eye_center = (left_eye + right_eye) / 2.0
                
                # Yaw (left-right): based on nose position relative to eye center
                nose_offset_x = nose_tip[0] - eye_center[0]
                eye_width = np.linalg.norm(eye_vector)
                yaw_deg = np.clip((nose_offset_x / (eye_width + 1e-6)) * 30.0, -45.0, 45.0)
                
                # Pitch (up-down): based on nose vertical position relative to eyes
                nose_offset_y = nose_tip[1] - eye_center[1]
                pitch_deg = np.clip((nose_offset_y / (eye_width + 1e-6)) * 25.0, -30.0, 30.0)

                # EAR for blink using standard eye indices
                left_eye_idx = (159, 145, 158, 153, 33, 133)
                right_eye_idx = (386, 374, 387, 380, 362, 263)
                ear_left = _eye_aspect_ratio(pts, left_eye_idx)
                ear_right = _eye_aspect_ratio(pts, right_eye_idx)
                ear = (ear_left + ear_right) / 2.0
                blink_now = ear < BLINK_EAR_THRESHOLD

        # eye contact determination
        eye_contact = (abs(yaw_deg) <= EYE_CONTACT_YAW_THRESHOLD_DEG) and (abs(pitch_deg) <= EYE_CONTACT_PITCH_THRESHOLD_DEG)

        if in_frame:
            if eye_contact:
                self.metrics.eye_contact_frames += 1
        else:
            self.metrics.out_of_frame_frames += 1

        if blink_now and not self.metrics.last_blink_state:
            self.metrics.blinks += 1
        self.metrics.last_blink_state = blink_now

        self.metrics.yaw_deg = yaw_deg
        self.metrics.pitch_deg = pitch_deg

        # emotions every N frames
        self._frame_index += 1
        if self._frame_index % EMOTION_ANALYZE_INTERVAL == 0:
            try:
                rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
                emo = DeepFace.analyze(rgb, actions=['emotion'], enforce_detection=False)
                # DeepFace returns dict or list; normalize
                if isinstance(emo, list):
                    emo = emo[0]
                dom = emo.get('dominant_emotion')
                scores = emo.get('emotion', {})
                if dom:
                    self.metrics.emotion_dominant = dom
                if scores:
                    self.metrics.emotion_scores = {k: float(v) for k, v in scores.items()}
            except Exception:
                pass

        return self.metrics

    @staticmethod
    def summarize(metrics: BehaviorMetrics) -> Dict[str, float]:
        frames = max(1, metrics.frames)
        eye_contact_pct = 100.0 * metrics.eye_contact_frames / frames
        attention_pct = 100.0 * (frames - metrics.out_of_frame_frames) / frames
        return {
            "eye_contact_percent": eye_contact_pct,
            "attention_percent": attention_pct,
            "blinks": float(metrics.blinks),
            "yaw_deg": float(metrics.yaw_deg),
            "pitch_deg": float(metrics.pitch_deg),
        }
