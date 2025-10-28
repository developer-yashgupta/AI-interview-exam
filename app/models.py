from dataclasses import dataclass, field
from typing import List, Optional, Dict
from datetime import datetime


@dataclass
class Student:
    id: Optional[int]
    name: str
    roll: str
    branch: str


@dataclass
class Session:
    id: Optional[int]
    student_id: int
    started_at: datetime
    ended_at: Optional[datetime] = None
    video_path: Optional[str] = None
    audio_path: Optional[str] = None
    transcript_path: Optional[str] = None
    disqualified: bool = False


@dataclass
class Metrics:
    eye_contact_percent: float = 0.0
    emotion_scores: Dict[str, float] = field(default_factory=dict)
    emotion_dominant: Optional[str] = None
    speech_wpm: float = 0.0
    speech_filler_count: int = 0
    attention_percent: float = 0.0
    blinks_count: int = 0
    warnings_count: int = 0
    notes: List[str] = field(default_factory=list)
