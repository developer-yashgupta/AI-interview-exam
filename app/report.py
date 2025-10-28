from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

from .config import REPORTS_DIR, WEIGHTS
from .models import Metrics, Student


def compute_score(metrics: Metrics) -> Dict[str, float]:
    subs = {
        "eye_contact": max(0.0, min(100.0, metrics.eye_contact_percent)) / 100.0,
        "emotions": float(max(metrics.emotion_scores.values(), default=0.0)) / 100.0,
        "speech_pace": min(1.0, metrics.speech_wpm / 140.0),  # target ~140 wpm
        "speech_clarity": max(0.0, 1.0 - (metrics.speech_filler_count / 20.0)),
        "attention": max(0.0, min(100.0, metrics.attention_percent)) / 100.0,
        "cheating": max(0.0, 1.0 - (metrics.warnings_count / 5.0)),
    }
    total = 0.0
    for k, w in WEIGHTS.items():
        total += subs.get(k, 0.0) * float(w)
    out = {**subs, "total": total * 100.0}
    return out


def generate_pdf(student: Student, session_id: int, metrics: Metrics) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    outfile = REPORTS_DIR / f"report_{student.roll}_{session_id}_{ts}.pdf"

    c = canvas.Canvas(str(outfile), pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(2*cm, height-2*cm, "Interview Report")
    c.setFont("Helvetica", 11)
    c.drawString(2*cm, height-3*cm, f"Name: {student.name}")
    c.drawString(2*cm, height-3.7*cm, f"Roll: {student.roll}")
    c.drawString(2*cm, height-4.4*cm, f"Branch: {student.branch}")
    c.drawString(2*cm, height-5.1*cm, f"Session ID: {session_id}")

    scores = compute_score(metrics)

    y = height - 6.3*cm
    c.setFont("Helvetica-Bold", 13)
    c.drawString(2*cm, y, "Metrics")
    y -= 0.7*cm
    c.setFont("Helvetica", 11)
    lines = [
        f"Eye contact: {metrics.eye_contact_percent:.1f}%",
        f"Attention: {metrics.attention_percent:.1f}%",
        f"Blinks: {metrics.blinks_count}",
        f"Dominant emotion: {metrics.emotion_dominant or '-'}",
        f"Speech WPM: {metrics.speech_wpm:.1f}",
        f"Filler words: {metrics.speech_filler_count}",
        f"Warnings: {metrics.warnings_count}",
    ]
    for line in lines:
        c.drawString(2*cm, y, line)
        y -= 0.6*cm

    y -= 0.4*cm
    c.setFont("Helvetica-Bold", 13)
    c.drawString(2*cm, y, "Scores")
    y -= 0.7*cm
    c.setFont("Helvetica", 11)
    for k in ["eye_contact", "emotions", "speech_pace", "speech_clarity", "attention", "cheating"]:
        c.drawString(2*cm, y, f"{k.replace('_',' ').title()}: {scores[k]*100:.1f}")
        y -= 0.6*cm

    y -= 0.4*cm
    c.setFont("Helvetica-Bold", 14)
    c.drawString(2*cm, y, f"Total Score: {scores['total']:.1f}")

    c.showPage()
    c.save()
    return outfile
