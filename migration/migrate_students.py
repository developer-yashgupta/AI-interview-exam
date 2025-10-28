from __future__ import annotations

import argparse
import re
from pathlib import Path

import cv2
import numpy as np
from deepface import DeepFace

from app import database as db
from app.models import Student
from app.config import DEEPFACE_MODEL, DETECTOR_BACKEND


def represent_image(img_bgr: np.ndarray) -> np.ndarray | None:
    try:
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        reps = DeepFace.represent(img_rgb, model_name=DEEPFACE_MODEL, detector_backend=DETECTOR_BACKEND, enforce_detection=False)
        if isinstance(reps, list) and reps:
            return np.array(reps[0]["embedding"], dtype=float)
    except Exception:
        return None
    return None


def parse_folder_name(name: str) -> tuple[str, str, str] | None:
    # Expect: <RollNo>_<Name>_<Branch>
    m = re.match(r"^([^_]+)_([^_]+)_(.+)$", name)
    if not m:
        return None
    roll, nm, branch = m.group(1), m.group(2), m.group(3)
    return roll, nm.replace('-', ' ').replace('.', ' '), branch


def migrate(dataset: Path):
    db.init_db()
    for sub in dataset.iterdir():
        if not sub.is_dir():
            continue
        parsed = parse_folder_name(sub.name)
        if not parsed:
            print(f"Skip folder (name format not matched): {sub}")
            continue
        roll, name, branch = parsed
        sid = db.add_student(name, roll, branch)
        student = Student(id=sid, name=name, roll=roll, branch=branch)
        cnt = 0
        for img_path in sub.glob("*.*"):
            if img_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp"}:
                continue
            img = cv2.imread(str(img_path))
            if img is None:
                continue
            emb = represent_image(img)
            if emb is None:
                continue
            db.add_face_embedding(student.id, emb, str(img_path))  # type: ignore[arg-type]
            cnt += 1
        print(f"Student {name} ({roll}) - added {cnt} faces")


def main():
    parser = argparse.ArgumentParser(description="Migrate student faces into SQLite database")
    parser.add_argument("--dataset", required=True, help="Path to dataset root (folders: Roll_Name_Branch)")
    args = parser.parse_args()

    migrate(Path(args.dataset))


if __name__ == "__main__":
    main()
