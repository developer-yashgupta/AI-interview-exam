from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

import numpy as np

from .config import DB_PATH
from .models import Student


SCHEMA = r"""
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS students (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  roll TEXT NOT NULL UNIQUE,
  branch TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS faces (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL,
  embedding TEXT NOT NULL,
  image_path TEXT,
  created_at TEXT NOT NULL,
  FOREIGN KEY(student_id) REFERENCES students(id)
);

CREATE TABLE IF NOT EXISTS sessions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL,
  started_at TEXT NOT NULL,
  ended_at TEXT,
  video_path TEXT,
  audio_path TEXT,
  transcript_path TEXT,
  disqualified INTEGER DEFAULT 0,
  FOREIGN KEY(student_id) REFERENCES students(id)
);

CREATE TABLE IF NOT EXISTS reports (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id INTEGER NOT NULL,
  pdf_path TEXT NOT NULL,
  summary_json TEXT NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY(session_id) REFERENCES sessions(id)
);
"""


def _ensure_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.executescript(SCHEMA)


@contextmanager
def connect():
    _ensure_db()
    con = sqlite3.connect(DB_PATH)
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db():
    _ensure_db()


def add_student(name: str, roll: str, branch: str) -> int:
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT OR IGNORE INTO students(name, roll, branch) VALUES (?, ?, ?)",
            (name, roll, branch),
        )
        # If roll existed, fetch id; else lastrowid
        if cur.lastrowid:
            return cur.lastrowid
        cur.execute("SELECT id FROM students WHERE roll=?", (roll,))
        row = cur.fetchone()
        return int(row[0])


def get_student_by_roll(roll: str) -> Optional[Student]:
    with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT id, name, roll, branch FROM students WHERE roll=?", (roll,))
        row = cur.fetchone()
        if not row:
            return None
        return Student(id=row[0], name=row[1], roll=row[2], branch=row[3])


def list_students() -> List[Student]:
    with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT id, name, roll, branch FROM students ORDER BY name")
        return [Student(id=r[0], name=r[1], roll=r[2], branch=r[3]) for r in cur.fetchall()]


def add_face_embedding(student_id: int, embedding: np.ndarray, image_path: Optional[str] = None) -> int:
    emb_list = embedding.astype(float).tolist()
    emb_json = json.dumps(emb_list)
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO faces(student_id, embedding, image_path, created_at) VALUES (?, ?, ?, ?)",
            (student_id, emb_json, image_path, datetime.utcnow().isoformat()),
        )
        return int(cur.lastrowid)


def _load_all_embeddings() -> List[Tuple[int, np.ndarray]]:
    with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT student_id, embedding FROM faces")
        rows = cur.fetchall()
        result: List[Tuple[int, np.ndarray]] = []
        for student_id, emb_json in rows:
            arr = np.array(json.loads(emb_json), dtype=float)
            result.append((int(student_id), arr))
        return result


def find_closest_student(embedding: np.ndarray) -> Optional[Tuple[int, float]]:
    """Return (student_id, distance) with smallest cosine distance, or None if DB empty."""
    items = _load_all_embeddings()
    if not items:
        return None

    # Normalize embedding
    def _normed(v: np.ndarray) -> np.ndarray:
        n = np.linalg.norm(v) + 1e-9
        return v / n

    e = _normed(embedding)
    best_sid: Optional[int] = None
    best_dist = 1e9
    for sid, emb in items:
        d = 1.0 - float(np.dot(e, _normed(emb)))  # cosine distance
        if d < best_dist:
            best_dist = d
            best_sid = sid
    if best_sid is None:
        return None
    return best_sid, best_dist


def start_session(student_id: int) -> int:
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO sessions(student_id, started_at) VALUES (?, ?)",
            (student_id, datetime.utcnow().isoformat()),
        )
        return int(cur.lastrowid)


def end_session(session_id: int, *, video_path: Optional[str] = None, audio_path: Optional[str] = None, transcript_path: Optional[str] = None, disqualified: bool = False) -> None:
    with connect() as con:
        con.execute(
            "UPDATE sessions SET ended_at=?, video_path=?, audio_path=?, transcript_path=?, disqualified=? WHERE id=?",
            (
                datetime.utcnow().isoformat(),
                video_path,
                audio_path,
                transcript_path,
                int(disqualified),
                session_id,
            ),
        )


def save_report(session_id: int, pdf_path: str, summary: dict) -> int:
    with connect() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO reports(session_id, pdf_path, summary_json, created_at) VALUES (?, ?, ?, ?)",
            (session_id, pdf_path, json.dumps(summary), datetime.utcnow().isoformat()),
        )
        return int(cur.lastrowid)
