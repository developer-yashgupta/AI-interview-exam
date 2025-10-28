from __future__ import annotations

import os
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

import cv2
import numpy as np

from .authentication import FaceAuthenticator
from .audio import AudioRecorder, OfflineSTT, TTS
from .behavior import BehaviorAnalyzer
from .cheating import CheatingMonitor
from .config import (
    AUDIO_DIR,
    DEFAULT_QUESTIONS,
    TRANSCRIPTS_DIR,
    VIDEO_DIR,
)
from .models import Metrics, Student
from .report import generate_pdf
from . import database as db


QUESTION_TIME_SEC = 10


class InterviewApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Interview AI App (Offline)")
        self.geometry("1400x900")
        self.resizable(True, True)
        self.configure(bg="#f0f0f0")

        self.student: Optional[Student] = None
        self.session_id: Optional[int] = None

        container = tk.Frame(self, bg="#f0f0f0")
        container.pack(fill=tk.BOTH, expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        self.container = container

        self.frames = {}
        for F in (HomeFrame, LoginFrame, ConductFrame, AddStudentFrame):
            frame = F(parent=container, controller=self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("HomeFrame")

    def show_frame(self, name: str):
        frame = self.frames[name]
        frame.tkraise()


class LoginFrame(tk.Frame):
    def __init__(self, parent, controller: InterviewApp):
        super().__init__(parent, bg="#2c3e50")
        self.controller = controller

        # Main container
        main_container = tk.Frame(self, bg="#2c3e50")
        main_container.grid(row=0, column=0, sticky="nsew", padx=50, pady=50)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header = tk.Frame(main_container, bg="#2c3e50")
        header.pack(fill=tk.X, pady=(0, 30))
        
        tk.Label(header, text="🔐 Face Authentication", 
                font=("SF Pro Display", 24, "bold"), 
                bg="#2c3e50", fg="#ecf0f1").pack(side=tk.LEFT)
        
        back_btn = tk.Button(header, text="← Back", 
                           font=("SF Pro Text", 14, "bold"),
                           bg="#FFB6C1", fg="black",
                           activebackground="#FF91A4", activeforeground="black",
                           relief=tk.FLAT, bd=0, cursor="hand2",
                           highlightthickness=0, width=8, height=1,
                           command=lambda: controller.show_frame("HomeFrame"))
        back_btn.pack(side=tk.RIGHT)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg="#FF91A4"))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg="#FFB6C1"))

        # Content area
        content_frame = tk.Frame(main_container, bg="#34495e", relief=tk.RAISED, bd=2)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        self.info = tk.StringVar(value="Position yourself in front of the camera for face recognition")
        info_label = tk.Label(content_frame, textvariable=self.info, 
                             font=("SF Pro Text", 16), 
                             bg="#34495e", fg="#ecf0f1")
        info_label.pack(pady=30)

        self.detect_btn = tk.Button(content_frame, text="🚀 Start Detection", 
                                   command=self.start_detection, 
                                   font=("SF Pro Text", 16, "bold"),
                                   bg="#87CEEB", fg="black",
                                   activebackground="#5DADE2", activeforeground="black",
                                   width=20, height=2,
                                   relief=tk.FLAT, bd=0, cursor="hand2",
                                   highlightthickness=0)
        self.detect_btn.pack(pady=20)
        self.detect_btn.bind("<Enter>", lambda e: self.detect_btn.config(bg="#5DADE2") if self.detect_btn['state'] == 'normal' else None)
        self.detect_btn.bind("<Leave>", lambda e: self.detect_btn.config(bg="#87CEEB") if self.detect_btn['state'] == 'normal' else None)

        self.result = tk.StringVar(value="")
        result_label = tk.Label(content_frame, textvariable=self.result, 
                               font=("SF Pro Text", 14), 
                               bg="#34495e", fg="#f39c12",
                               wraplength=600)
        result_label.pack(pady=20)

    def start_detection(self):
        self.detect_btn.config(state=tk.DISABLED)
        auth = FaceAuthenticator()

        def _update(frame, student, dist):  # noqa: ARG001
            txt = "Detecting…"
            if student is not None:
                txt = f"Recognized: {student.name} | Roll: {student.roll} | Branch: {student.branch}"
            self.result.set(txt)

        def _run():
            st = auth.recognize_from_camera(update_cb=_update, timeout_sec=20)
            if not st:
                self.info.set("Not recognized. Try again.")
                self.detect_btn.config(state=tk.NORMAL)
                return
            # Set student and create session before switching frame
            self.controller.student = st
            try:
                self.controller.session_id = db.start_session(st.id)  # type: ignore[arg-type]
            except Exception as e:
                self.info.set(f"Session error: {e}")
                self.detect_btn.config(state=tk.NORMAL)
                return
            # Navigate to interview only after successful setup
            self.after(100, lambda: self.controller.show_frame("ConductFrame"))

        threading.Thread(target=_run, daemon=True).start()


class HomeFrame(tk.Frame):
    def __init__(self, parent, controller: InterviewApp):
        super().__init__(parent, bg="#2c3e50")
        self.controller = controller
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Main container
        main_container = tk.Frame(self, bg="#2c3e50")
        main_container.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)

        # Header section
        header_frame = tk.Frame(main_container, bg="#2c3e50")
        header_frame.pack(fill=tk.X, pady=(0, 50))
        
        # Title with modern styling
        title = tk.Label(header_frame, text="AI Interview System", 
                        font=("SF Pro Display", 42, "bold"), 
                        bg="#2c3e50", fg="#ecf0f1")
        title.pack()
        
        subtitle = tk.Label(header_frame, text="Intelligent Assessment & Face Recognition", 
                           font=("SF Pro Text", 18), 
                           bg="#2c3e50", fg="#bdc3c7")
        subtitle.pack(pady=(10, 0))

        # Main content area
        content_frame = tk.Frame(main_container, bg="#34495e", relief=tk.RAISED, bd=2)
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 30))
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # Action buttons section
        buttons_frame = tk.Frame(content_frame, bg="#34495e")
        buttons_frame.grid(row=1, column=0, pady=60)

        # Modern button styling
        btn_style = {
            "font": ("SF Pro Text", 16, "bold"),
            "width": 20,
            "height": 3,
            "relief": tk.FLAT,
            "cursor": "hand2",
            "bd": 0,
            "highlightthickness": 0
        }

                # Give Interview button
        interview_btn = tk.Button(buttons_frame, text="🎯 Start Interview", 
                                 bg="#87CEEB", fg="black",
                                 activebackground="#5DADE2", activeforeground="black",
                                 command=lambda: controller.show_frame("LoginFrame"),
                                 **btn_style)
        interview_btn.grid(row=0, column=0, padx=25, pady=20)
        interview_btn.bind("<Enter>", lambda e: interview_btn.config(bg="#5DADE2"))
        interview_btn.bind("<Leave>", lambda e: interview_btn.config(bg="#87CEEB"))

        # Add Student button
        student_btn = tk.Button(buttons_frame, text="👤 Add Student", 
                               bg="#90EE90", fg="black",
                               activebackground="#77DD77", activeforeground="black",
                               command=lambda: controller.show_frame("AddStudentFrame"),
                               **btn_style)
        student_btn.grid(row=0, column=1, padx=25, pady=20)
        student_btn.bind("<Enter>", lambda e: student_btn.config(bg="#77DD77"))
        student_btn.bind("<Leave>", lambda e: student_btn.config(bg="#90EE90"))

        # Footer section
        footer_frame = tk.Frame(main_container, bg="#2c3e50")
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        features_text = "✨ Features: Face Authentication • MCQ Questions • Real-time Analysis • PDF Reports"
        features = tk.Label(footer_frame, text=features_text,
                           font=("SF Pro Text", 14), 
                           bg="#2c3e50", fg="#95a5a6")
        features.pack(pady=20)


class ConductFrame(tk.Frame):
    def __init__(self, parent, controller: InterviewApp):
        super().__init__(parent, bg="#2c3e50")
        self.controller = controller
        self.tts = TTS()
        self.audio = AudioRecorder()
        self.stt = OfflineSTT()
        self.behavior = BehaviorAnalyzer()
        self.cheat = CheatingMonitor()
        self.video_writer = None
        self.cap = None
        self.running = False
        self._current_frame = None

        # Multiple-choice questions from config: list of dicts with keys: text, options, correct
        self.questions = list(DEFAULT_QUESTIONS)
        self.q_index = 0
        self.time_left = QUESTION_TIME_SEC
        self.metrics = Metrics()
        self.selected_answers = [None] * len(self.questions)
        self.phone_detection_cooldown = 0  # Prevent repeated phone warnings
        self.auto_started = False  # Track if interview has been auto-started

        # Main container with padding
        main_container = tk.Frame(self, bg="#2c3e50")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        header = tk.Frame(main_container, bg="#2c3e50")
        header.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(header, text="📝 Live Interview", 
                font=("SF Pro Display", 22, "bold"), 
                bg="#2c3e50", fg="#ecf0f1").pack(side=tk.LEFT)
        
        back_btn = tk.Button(header, text="← Back", 
                           font=("SF Pro Text", 14, "bold"),
                           bg="#FFB6C1", fg="black",
                           activebackground="#FF91A4", activeforeground="black",
                           relief=tk.FLAT, bd=0, cursor="hand2",
                           highlightthickness=0, width=8, height=1,
                           command=self._safe_back)
        back_btn.pack(side=tk.RIGHT)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg="#FF91A4"))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg="#FFB6C1"))
        
        self.student_lbl = tk.StringVar(value="")
        student_info = tk.Label(main_container, textvariable=self.student_lbl, 
                               font=("SF Pro Text", 14), 
                               bg="#2c3e50", fg="#f39c12")
        student_info.pack(pady=(0, 15))

        # Create two-column layout
        content_frame = tk.Frame(main_container, bg="#2c3e50")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left column - Video preview
        left_frame = tk.Frame(content_frame, bg="#34495e", relief=tk.RAISED, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(left_frame, text="📹 Live Camera", 
                font=("SF Pro Text", 16, "bold"), 
                bg="#34495e", fg="#ecf0f1").pack(pady=10)
        
        self.video_preview = tk.Label(left_frame, bg="black", relief=tk.SUNKEN, bd=2)
        self.video_preview.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        # Right column - Questions and controls
        right_frame = tk.Frame(content_frame, bg="#34495e", relief=tk.RAISED, bd=2)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        # Question section
        question_frame = tk.Frame(right_frame, bg="#34495e")
        question_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(question_frame, text="❓ Current Question", 
                font=("SF Pro Text", 16, "bold"), 
                bg="#34495e", fg="#ecf0f1").pack(anchor="w")

        self.question_lbl = tk.StringVar(value="")
        question_display = tk.Label(question_frame, textvariable=self.question_lbl, 
                                   font=("SF Pro Text", 13), 
                                   wraplength=450, justify=tk.LEFT, 
                                   bg="#34495e", fg="#f8f9fa",
                                   relief=tk.SUNKEN, bd=1)
        question_display.pack(fill=tk.X, pady=(10, 0))

        # MCQ options (A/B/C/D)
        self.options_frame = tk.Frame(right_frame, bg="#34495e")
        self.options_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(self.options_frame, text="📋 Select Answer:", 
                font=("SF Pro Text", 14, "bold"), 
                bg="#34495e", fg="#ecf0f1").grid(row=0, column=0, sticky="w", pady=(0,10))
        
        self.selected_var = tk.StringVar(value="")
        self.selected_var.trace('w', self._on_answer_selected)  # Update button when answer selected
        self.option_buttons = []
        for i in range(4):
            rb = tk.Radiobutton(
                self.options_frame,
                text="",
                variable=self.selected_var,
                value=chr(ord('A') + i),
                anchor="w",
                justify=tk.LEFT,
                font=("SF Pro Text", 12),
                bg="#34495e", fg="#ecf0f1",
                selectcolor="#3498db",
                activebackground="#34495e",
                activeforeground="#ecf0f1"
            )
            rb.grid(row=i+1, column=0, sticky="w", pady=3, padx=10)
            self.option_buttons.append(rb)

        # Control buttons
        ctrl = tk.Frame(right_frame, bg="#34495e")
        ctrl.pack(fill=tk.X, padx=15, pady=15)
        
        btn_style = {
            "font": ("SF Pro Text", 13, "bold"), 
            "relief": tk.FLAT, 
            "bd": 0, 
            "cursor": "hand2", 
            "width": 12, 
            "height": 2,
            "highlightthickness": 0
        }
        
        self.start_btn = tk.Button(ctrl, text="🚀 Starting...", bg="#90EE90", fg="black", 
                                  activebackground="#77DD77", activeforeground="black",
                                  command=self.start_question, state=tk.DISABLED, **btn_style)
        self.start_btn.grid(row=0, column=0, padx=5)
        self.start_btn.bind("<Enter>", lambda e: self.start_btn.config(bg="#77DD77") if self.start_btn['state'] == 'normal' else None)
        self.start_btn.bind("<Leave>", lambda e: self.start_btn.config(bg="#90EE90") if self.start_btn['state'] == 'normal' else None)
        
        # Only keep finish button - remove next button to prevent crashes
        self.finish_btn = tk.Button(ctrl, text="🏁 Finish Test", bg="#FFB6C1", fg="black", 
                                   activebackground="#FF91A4", activeforeground="black",
                                   command=self._show_final_results, 
                                   state=tk.NORMAL, **btn_style)
        self.finish_btn.grid(row=0, column=1, padx=5)  # Center the finish button
        self.finish_btn.bind("<Enter>", lambda e: self.finish_btn.config(bg="#FF91A4") if self.finish_btn['state'] == 'normal' else None)
        self.finish_btn.bind("<Leave>", lambda e: self.finish_btn.config(bg="#FFB6C1") if self.finish_btn['state'] == 'normal' else None)

        # Status section
        status_frame = tk.Frame(right_frame, bg="#34495e")
        status_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.timer_lbl = tk.StringVar(value="⏰ Time: --")
        timer_display = tk.Label(status_frame, textvariable=self.timer_lbl, 
                                font=("SF Pro Text", 14, "bold"), 
                                bg="#34495e", fg="#f39c12")
        timer_display.pack(anchor="w")

        self.status_lbl = tk.StringVar(value="📊 Status: Ready")
        status_display = tk.Label(status_frame, textvariable=self.status_lbl, 
                                 font=("SF Pro Text", 12), 
                                 bg="#34495e", fg="#3498db")
        status_display.pack(anchor="w", pady=(5, 0))
        
        self.metrics_lbl = tk.StringVar(value="⚠️ Warnings: 0")
        metrics_display = tk.Label(status_frame, textvariable=self.metrics_lbl, 
                                  font=("SF Pro Text", 12), 
                                  bg="#34495e", fg="#e67e22")
        metrics_display.pack(anchor="w", pady=(5, 0))

        self._initialized = False
    
    def tkraise(self, aboveThis=None):
        """Override tkraise to reset state when frame is shown."""
        super().tkraise(aboveThis)
        # Reset state when entering interview
        if not self._initialized:
            self._initialized = True
            self.behavior = BehaviorAnalyzer()
            self.cheat = CheatingMonitor()
            self.q_index = 0
            self.metrics = Metrics()
            # Auto-start the interview after a short delay
            self.after(2000, self._auto_start_interview)  # 2 second delay
            self.running = False
            self.after(100, self._init_student)

    def _safe_back(self):
        self._stop_all()
        self._initialized = False  # Allow re-init on next visit
        self.auto_started = False  # Reset auto-start flag
        self.controller.show_frame("HomeFrame")

    def _stop_all(self):
        self.running = False
        if self.video_writer:
            try:
                self.video_writer.release()
            except Exception:
                pass
            self.video_writer = None
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None

    def _init_student(self):
        st = self.controller.student
        sid = self.controller.session_id
        if st and sid:
            self.student_lbl.set(f"👤 {st.name} | 🎓 Roll: {st.roll} | 🏛️ Branch: {st.branch}")
            self.status_lbl.set("📊 Status: Ready")
            self._update_question()
        else:
            self.question_lbl.set("⚠️ No student authenticated. Please return to Home and try face login again.")
            self.student_lbl.set("")
            self.status_lbl.set("📊 Status: Authentication required")
            self.start_btn.config(state=tk.DISABLED)
    
    def _auto_start_interview(self):
        """Auto-start the interview if not already started."""
        if not self.auto_started and not self.running:
            print("🚀 Auto-starting interview...")
            self.auto_started = True
            # Check if student is authenticated
            if hasattr(self.controller, 'student') and self.controller.student:
                self.status_lbl.set("📊 Status: Auto-starting interview...")
                self._countdown_start(3)  # 3-second countdown
            else:
                print("⚠️ Cannot auto-start: No student authenticated")
                self.start_btn.config(text="❌ No Student", bg="#FFB6C1")
                self.status_lbl.set("📊 Status: Authentication required")
    
    def _countdown_start(self, count):
        """Show countdown before starting interview."""
        if count > 0:
            self.start_btn.config(text=f"🚀 Starting in {count}...", bg="#FFD700")
            self.status_lbl.set(f"📊 Status: Interview starting in {count} seconds...")
            self.after(1000, lambda: self._countdown_start(count - 1))
        else:
            self.start_btn.config(text="🎯 Interview Started!", bg="#87CEEB")
            self.status_lbl.set("📊 Status: Interview in progress")
            self.start_question()

    def _update_question(self):
        if self.q_index < len(self.questions):
            # Show current question immediately (no need to click start again)
            qd = self.questions[self.q_index]
            q_text = qd.get("text", str(qd))
            opts = qd.get("options", [])
            self.question_lbl.set(f"⏰ Question {self.q_index+1} of {len(self.questions)} (10s timer): {q_text}")
            
            # Show options
            for i, rb in enumerate(self.option_buttons):
                try:
                    rb.config(text=opts[i])
                except Exception:
                    rb.config(text=f"{chr(ord('A')+i)})")
            
            # Clear previous selection and reset timer
            self.selected_var.set("")
            self.time_left = QUESTION_TIME_SEC
            self.timer_lbl.set(f"⏰ Time: {self.time_left}s")
            
            # Reset button states
            self.start_btn.config(state=tk.DISABLED, bg="#D3D3D3", text="🎯 In Progress")
            self.finish_btn.config(state=tk.NORMAL, bg="#FFB6C1")  # Always available to finish early
            
            # Start recording and timer
            self._start_recording_and_timer()
        else:
            self.question_lbl.set("✅ All questions completed! Click 'Finish Interview' to generate report.")
            self.start_btn.config(state=tk.DISABLED, bg="#D3D3D3")
            self.finish_btn.config(state=tk.NORMAL, bg="#90EE90")  # Highlight finish button
    
    def _start_recording_and_timer(self):
        """Start recording, audio, and timer for current question"""
        # Speak question in background
        qd = self.questions[self.q_index]
        q_text = qd.get("text", str(qd))
        threading.Thread(target=lambda: self.tts.speak(q_text), daemon=True).start()
        
        # Start recording
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        base = f"{self.controller.student.roll}_{self.controller.session_id}_{self.q_index+1}_{ts}"  # type: ignore[union-attr]
        vid_path = VIDEO_DIR / f"{base}.avi"
        aud_path = AUDIO_DIR / f"{base}.wav"
        self._start_video_and_analysis(vid_path)
        self.audio.start(aud_path)
        # Start STT
        self.stt.start()
        self.status_lbl.set("📊 Status: Recording... (10s per question - auto-advance)")
        # Start timer
        self._tick()

    def _tick(self):
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_lbl.set(f"⏰ Time: {self.time_left}s")
            self.after(1000, self._tick)
        else:
            # Time up - auto advance to next question
            self.timer_lbl.set("⏰ Time Up! Moving to next question...")
            print(f"⏰ Time up for question {self.q_index + 1}")
            # Auto-advance to next question
            self.after(1000, self._auto_next_question)  # Small delay before advancing
    
    def _auto_next_question(self):
        """Auto-advance to next question when timer expires"""
        print(f"🔄 Auto-advancing from question {self.q_index + 1}")
        
        # Save current answer (if any)
        sel = self.selected_var.get() or None
        self.selected_answers[self.q_index] = sel
        print(f"💾 Auto-saved answer: {sel or 'No answer'}")
        
        # Stop current recording
        self._stop_current_recording()
        time.sleep(0.3)  # Give time for cleanup
        
        # Move to next question or show results
        if self.q_index + 1 < len(self.questions):
            self.q_index += 1
            print(f"➡️ Moving to question {self.q_index + 1}")
            self._update_question()
        else:
            print("🏁 All questions completed - showing results")
            self._show_final_results()
    
    def _show_final_results(self):
        """Show final results without complex operations that might crash"""
        print("📊 Computing final results...")
        
        # Stop all recording first
        self.running = False
        self._stop_all()
        
        # Compute score
        total = len(self.questions)
        correct = 0
        
        for idx, qd in enumerate(self.questions):
            correct_opt = qd.get("correct")
            chosen = self.selected_answers[idx]
            is_right = (chosen == correct_opt)
            if is_right:
                correct += 1
            print(f"Q{idx+1}: {chosen or 'No answer'} - {'✓' if is_right else '✗'} (Correct: {correct_opt})")
        
        percentage = (correct / total) * 100 if total > 0 else 0
        
        # Create simple results message
        result_lines = [
            f"🎉 Interview Completed!",
            f"",
            f"📊 Final Score: {correct}/{total} ({percentage:.1f}%)",
            f"⚠️ Warnings: {self.metrics.warnings_count if hasattr(self, 'metrics') else 0}",
            f"",
            f"📋 Question Details:",
        ]
        
        for idx, qd in enumerate(self.questions):
            correct_opt = qd.get("correct")
            chosen = self.selected_answers[idx]
            is_right = (chosen == correct_opt)
            
            if chosen:
                status = "✅ Correct" if is_right else "❌ Wrong"
            else:
                status = "⏭️ No Answer"
                
            result_lines.append(f"Q{idx+1}: Your answer: {chosen or 'None'} | Correct: {correct_opt} | {status}")
        
        result_message = "\n".join(result_lines)
        
        # Show results directly on the screen
        print("✅ Displaying results on screen...")
        self._display_results_on_screen(result_message, correct, total, percentage)
        
        # Also show in message box as backup (try-catch to prevent crashes)
        try:
            simple_message = f"🎉 TEST COMPLETED!\n\n📊 Score: {correct}/{total} ({percentage:.1f}%)\n\nClick OK to return home."
            messagebox.showinfo("Test Results", simple_message)
            print("📊 Results message box displayed successfully!")
        except Exception as e:
            print(f"❌ Error showing message box: {e}")
        
        # Auto return to home after showing results
        print("🏠 Auto-returning to home in 3 seconds...")
        self.after(3000, lambda: self.controller.show_frame("HomeFrame"))
    
    def _display_results_on_screen(self, result_message, correct, total, percentage):
        """Display results directly on the interview screen"""
        # Hide question elements
        self.question_lbl.set("")
        for rb in self.option_buttons:
            rb.grid_remove()
        
        # Show results
        color = "#27ae60" if percentage >= 60 else "#e74c3c"
        
        self.question_lbl.set(f"🎉 TEST COMPLETED!\n\n📊 Final Score: {correct}/{total} ({percentage:.1f}%)")
        
        # Update status
        self.status_lbl.set(f"✅ Interview completed - Score: {correct}/{total}")
        self.timer_lbl.set("⏰ Test finished!")
        
        # Update button
        self.start_btn.config(text="🏠 Return Home", state=tk.NORMAL, bg="#3498db", 
                             command=lambda: self.controller.show_frame("HomeFrame"))
        self.finish_btn.config(text="🏠 Return Home", bg="#3498db",
                              command=lambda: self.controller.show_frame("HomeFrame"))
        
        print("📺 Results displayed on screen successfully!")

    def start_question(self):
        """Start the first question - called by auto-start"""
        self.start_btn.config(state=tk.DISABLED)
        # Update question will handle everything
        self._update_question()

    def _start_video_and_analysis(self, out_path: Path):
        """Unified loop: record video, show preview, run behavior + cheating analysis."""
        try:
            # Ensure previous camera is closed
            if self.cap:
                try:
                    self.cap.release()
                except:
                    pass
                self.cap = None
                time.sleep(0.1)  # Give time for camera to be released
            
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                self.status_lbl.set("❌ Camera not available")
                return
            
            # Set camera properties for stability
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 20)
            
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = 15  # Reduced for stability
            fourcc = cv2.VideoWriter_fourcc(*"MJPG")
            self.video_writer = cv2.VideoWriter(str(out_path), fourcc, fps, (width, height))
            self.running = True
        except Exception as e:
            self.status_lbl.set(f"❌ Camera error: {str(e)}")
            return

        def _loop():
            frame_count = 0
            while self.running and self.cap and self.video_writer:
                try:
                    ret, frame = self.cap.read()
                    if not ret:
                        time.sleep(0.05)
                        continue
                    
                    frame_count += 1
                    self._current_frame = frame.copy()
                    
                    # Write to disk
                    if self.video_writer:
                        self.video_writer.write(frame)
                    
                    # Reduce analysis frequency to prevent crashes
                    if frame_count % 5 == 0:  # Process every 5th frame
                        try:
                            # Behavior analysis (still used for non-cheating metrics)
                            m = self.behavior.process_frame(frame)
                            
                            # Phone detection with shorter cooldown
                            phone_found = False
                            if self.phone_detection_cooldown <= 0:
                                # Simple test: detect when something covers lower part of screen
                                phone_found = self._detect_phone_test(frame)
                                if phone_found:
                                    self.phone_detection_cooldown = 90  # 90 frames = ~3 seconds cooldown
                                    print("📱 Phone detected! Warning triggered.")
                            else:
                                self.phone_detection_cooldown -= 1
                            
                            st = self.cheat.process(phone_found)
                            
                            # Update metrics
                            self.metrics.eye_contact_percent = 100.0 * m.eye_contact_frames / max(1, m.frames)
                            self.metrics.attention_percent = 100.0 * (m.frames - m.out_of_frame_frames) / max(1, m.frames)
                            self.metrics.blinks_count = m.blinks
                            self.metrics.emotion_dominant = m.emotion_dominant
                            self.metrics.emotion_scores = m.emotion_scores or {}
                            self.metrics.warnings_count = st.warnings
                            
                            # Update UI
                            self.metrics_lbl.set(f"⚠️ Warnings: {st.warnings}")
                            
                            if st.disqualified:
                                self.status_lbl.set("📊 Status: DISQUALIFIED")
                                self.running = False
                                self._end_current(force=True)
                                break
                        except Exception as e:
                            print(f"Analysis error: {e}")
                            # Continue without analysis if it fails
                    
                    # Show live preview (scale down for UI)
                    if frame_count % 3 == 0:  # Update preview every 3rd frame
                        self._update_video_preview(frame)
                    
                    time.sleep(0.033)  # ~30 FPS
                
                except Exception as e:
                    print(f"Frame processing error: {e}")
                    time.sleep(0.1)
                    continue
            
            # Cleanup
            self._stop_all()

        threading.Thread(target=_loop, daemon=True).start()

    def _update_video_preview(self, frame_bgr):
        """Update the Tkinter video preview label."""
        try:
            if frame_bgr is None or frame_bgr.size == 0:
                return
            
            rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            img = img.resize((480, 360), Image.Resampling.LANCZOS)
            imgtk = ImageTk.PhotoImage(image=img)
            
            # Use after_idle to ensure thread safety
            self.after_idle(lambda: self._set_preview_image(imgtk))
        except Exception as e:
            print(f"Preview update error: {e}")
    
    def _set_preview_image(self, imgtk):
        """Thread-safe method to set preview image."""
        try:
            self.video_preview.imgtk = imgtk
            self.video_preview.configure(image=imgtk)
        except Exception as e:
            print(f"Preview set error: {e}")
    
    def _detect_phone_simple(self, frame):
        """Simple phone detection - detects any dark rectangular object for testing."""
        try:
            if frame is None or frame.size == 0:
                return False
            
            # Convert to grayscale for simpler detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Apply threshold to get dark objects
            _, thresh = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY_INV)
            
            # Find contours
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                # Check if contour is large enough
                area = cv2.contourArea(contour)
                if area > 2000:  # Minimum area for phone-like object
                    # Get bounding rectangle
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Check aspect ratio (rectangular objects)
                    aspect_ratio = w / h if h > 0 else 0
                    
                    # Look for rectangular objects
                    if 0.2 < aspect_ratio < 5.0:
                        # Check position (anywhere in frame for testing)
                        frame_height, frame_width = frame.shape[:2]
                        frame_area = frame_height * frame_width
                        
                        # Size validation
                        if area > frame_area * 0.01 and area < frame_area * 0.3:
                            print(f"Dark object detected (phone?): area={area}, ratio={aspect_ratio:.2f}, pos=({x},{y})")
                            return True
            
            return False
            
        except Exception as e:
            print(f"Phone detection error: {e}")
            return False
    
    def _detect_phone_test(self, frame):
        """Simple test detection - looks for any significant object in lower screen area."""
        try:
            if frame is None or frame.size == 0:
                return False
            
            height, width = frame.shape[:2]
            
            # Focus on lower third of the frame
            lower_region = frame[int(height * 0.6):, :]
            
            # Convert to HSV
            hsv = cv2.cvtColor(lower_region, cv2.COLOR_BGR2HSV)
            
            # Look for dark objects (phones are usually dark)
            lower_dark = np.array([0, 0, 0])
            upper_dark = np.array([180, 255, 100])
            mask = cv2.inRange(hsv, lower_dark, upper_dark)
            
            # Count dark pixels
            dark_pixels = cv2.countNonZero(mask)
            total_pixels = lower_region.shape[0] * lower_region.shape[1]
            
            # If more than 15% of lower region is dark, consider it a phone
            if dark_pixels > total_pixels * 0.15:
                print(f"Detected dark object: {dark_pixels}/{total_pixels} = {dark_pixels/total_pixels:.2%}")
                return True
                
            return False
            
        except Exception as e:
            print(f"Phone test detection error: {e}")
            return False
    
    def _on_answer_selected(self, *args):
        """Called when an answer is selected - update status"""
        if self.selected_var.get():
            # Answer selected - update status
            self.status_lbl.set(f"📊 Status: Answer '{self.selected_var.get()}' selected ✓")
        else:
            # No answer - show recording status
            if hasattr(self, 'running') and self.running:
                self.status_lbl.set("📊 Status: Recording... Select answer or wait for timer")

    def _end_current(self, force: bool = False):
        # Stop recordings
        self.running = False
        self._stop_all()
        
        apath = self.audio.stop()
        transcript_text = self.stt.stop()
        
        # Persist transcript only if available
        tpath: Optional[Path] = None
        if transcript_text:
            TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            tpath = TRANSCRIPTS_DIR / f"answer_{self.controller.student.roll}_Q{self.q_index+1}_{ts}.txt"  # type: ignore[union-attr]
            tpath.write_text(transcript_text)

        # crude speech metrics from transcript + written
        combined_text = transcript_text or ""
        words = combined_text.split()
        self.metrics.speech_wpm = max(0.0, len(words) / (QUESTION_TIME_SEC / 60.0))
        fillers = {"um", "uh", "like", "you know", "basically"}
        self.metrics.speech_filler_count += sum(1 for w in words if w.lower() in fillers)

        # record selected answer for scoring
        sel = self.selected_var.get() or None
        self.selected_answers[self.q_index] = sel

        # update session record with paths
        if self.controller.session_id is not None:
            db.end_session(
                self.controller.session_id,
                video_path=None,  # path stored by writer already
                audio_path=str(apath) if apath else None,
                transcript_path=str(tpath) if tpath else None,
                disqualified=self.cheat.state.disqualified,
            )

        # Update status based on answer selection
        self._on_answer_selected()  # Refresh status
        
        print(f"✅ Question {self.q_index + 1} recording ended")
            
        self.status_lbl.set("📊 Status: Question ended")
        if force:
            messagebox.showwarning("Disqualified", "Interview ended due to repeated violations.")


    def _stop_current_recording(self):
        """Stop current recording without button management"""
        print("� Stopping current recording...")
        self.running = False
        self._stop_all()
        
        # Stop audio and STT
        apath = self.audio.stop()
        transcript_text = self.stt.stop()
        
        # Save transcript if available
        tpath = None
        if transcript_text:
            TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            tpath = TRANSCRIPTS_DIR / f"answer_{self.controller.student.roll}_Q{self.q_index+1}_{ts}.txt"  # type: ignore[union-attr]
            tpath.write_text(transcript_text)
            print(f"💬 Transcript saved: {tpath.name}")
        
        # Update session record
        if self.controller.session_id is not None:
            db.end_session(
                self.controller.session_id,
                video_path=None,
                audio_path=str(apath) if apath else None,
                transcript_path=str(tpath) if tpath else None,
                disqualified=self.cheat.state.disqualified,
            )
        
        print("✅ Recording stopped successfully")

    def finish_interview(self):
        print("🏁 Starting interview finish process...")
        
        # Ensure we stop any current recording cleanly
        if self.running:
            print("🛑 Stopping active recording...")
            self._stop_current_recording()
            time.sleep(0.5)  # Give time for cleanup
        
        # Additional safety cleanup
        self.running = False
        self._stop_all()
        time.sleep(0.2)  # Extra time for all resources to close
        
        self.auto_started = False  # Reset auto-start flag for next interview
        
        if self.controller.session_id is None or self.controller.student is None:
            print("❌ No session or student found")
            self.controller.show_frame("HomeFrame")
            return
            
        print("📊 Computing MCQ score...")
        
        # Compute MCQ score
        total = len(self.questions)
        correct = 0
        detailed = []
        
        for idx, qd in enumerate(self.questions):
            correct_opt = qd.get("correct")
            chosen = self.selected_answers[idx]
            is_right = (chosen == correct_opt)
            if is_right:
                correct += 1
            detailed.append({
                "q": qd.get("text"),
                "chosen": chosen or "Not Answered",
                "correct": correct_opt,
                "is_correct": is_right,
            })
            print(f"Q{idx+1}: {chosen or 'Skipped'} - {'✓' if is_right else '✗'}")

        # Calculate percentage
        percentage = (correct / total) * 100 if total > 0 else 0
        
        print(f"📈 Final Score: {correct}/{total} ({percentage:.1f}%)")
        
        # Create detailed results message
        result_details = []
        result_details.append(f"🎯 Final Results for {self.controller.student.name}")
        result_details.append(f"📊 Score: {correct}/{total} questions correct ({percentage:.1f}%)")
        result_details.append(f"⚠️ Warnings: {self.metrics.warnings_count}")
        result_details.append("")
        result_details.append("📋 Question Details:")
        
        for idx, detail in enumerate(detailed):
            status = "✅ Correct" if detail["is_correct"] else "❌ Wrong"
            if detail["chosen"] == "Not Answered":
                status = "⏭️ Skipped"
            result_details.append(f"Q{idx+1}: {detail['chosen']} - {status}")
        
        result_message = "\n".join(result_details)
        
        try:
            # Create PDF report and store in DB
            print("📄 Generating PDF report...")
            pdf = generate_pdf(self.controller.student, self.controller.session_id, self.metrics)
            
            print("💾 Saving to database...")
            db.save_report(self.controller.session_id, str(pdf), {
                "metrics": {
                    "eye_contact_percent": self.metrics.eye_contact_percent,
                    "attention_percent": self.metrics.attention_percent,
                    "blinks_count": self.metrics.blinks_count,
                    "emotion_dominant": self.metrics.emotion_dominant,
                    "speech_wpm": self.metrics.speech_wpm,
                    "filler_words": self.metrics.speech_filler_count,
                    "warnings": self.metrics.warnings_count,
                },
                "mcq_score": {"correct": correct, "total": total, "details": detailed},
            })
            
            # Show detailed results
            print("✅ Interview completed successfully!")
            messagebox.showinfo("🎉 Interview Completed!", 
                              f"{result_message}\n\n📄 Report saved to:\n{pdf}")
                              
        except Exception as e:
            print(f"❌ Error generating report: {e}")
            # Still show results even if PDF fails
            messagebox.showinfo("🎉 Interview Completed!", 
                              f"{result_message}\n\n⚠️ Report generation failed: {str(e)}")
        
        # Return to home with a small delay to ensure message is seen
        self.after(2000, lambda: self.controller.show_frame("HomeFrame"))
    
    def _show_results_window(self, correct, total, detailed, pdf_path):
        """Show detailed results in a custom window"""
        results_window = tk.Toplevel(self)
        results_window.title("🎉 Interview Results")
        results_window.geometry("600x500")
        results_window.configure(bg="#2c3e50")
        results_window.resizable(False, False)
        
        # Center the window
        results_window.transient(self)
        results_window.grab_set()
        
        # Header
        header_frame = tk.Frame(results_window, bg="#34495e", height=80)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="🎯 Interview Results", 
                font=("SF Pro Display", 20, "bold"), 
                bg="#34495e", fg="#ecf0f1").pack(expand=True)
        
        # Score section
        score_frame = tk.Frame(results_window, bg="#2c3e50")
        score_frame.pack(fill=tk.X, padx=20, pady=10)
        
        percentage = (correct / total) * 100 if total > 0 else 0
        score_color = "#27ae60" if percentage >= 60 else "#e74c3c"
        
        tk.Label(score_frame, text=f"Final Score: {correct}/{total}", 
                font=("SF Pro Text", 18, "bold"), 
                bg="#2c3e50", fg=score_color).pack()
        
        tk.Label(score_frame, text=f"Percentage: {percentage:.1f}%", 
                font=("SF Pro Text", 14), 
                bg="#2c3e50", fg=score_color).pack()
        
        # Questions details
        details_frame = tk.Frame(results_window, bg="#2c3e50")
        details_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollable text for questions
        text_frame = tk.Frame(details_frame, bg="#34495e")
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_widget = tk.Text(text_frame, bg="#34495e", fg="#ecf0f1", 
                             font=("SF Pro Text", 11), yscrollcommand=scrollbar.set)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)
        
        # Add question details
        for idx, detail in enumerate(detailed):
            status = "✅ Correct" if detail["is_correct"] else "❌ Wrong"
            if detail["chosen"] == "Not Answered":
                status = "⏭️ Skipped"
            
            text_widget.insert(tk.END, f"Question {idx+1}:\n")
            text_widget.insert(tk.END, f"Your Answer: {detail['chosen']}\n")
            text_widget.insert(tk.END, f"Correct Answer: {detail['correct']}\n")
            text_widget.insert(tk.END, f"Status: {status}\n\n")
        
        text_widget.config(state=tk.DISABLED)
        
        # Buttons
        button_frame = tk.Frame(results_window, bg="#2c3e50")
        button_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Button(button_frame, text="🏠 Return to Home", 
                 font=("SF Pro Text", 12, "bold"), bg="#3498db", fg="white",
                 command=lambda: [results_window.destroy(), self.controller.show_frame("HomeFrame")],
                 width=20, height=2).pack(side=tk.RIGHT, padx=5)
        
        if pdf_path:
            tk.Button(button_frame, text="📄 Open Report", 
                     font=("SF Pro Text", 12, "bold"), bg="#27ae60", fg="white",
                     command=lambda: os.startfile(str(pdf_path)) if os.name == 'nt' else os.system(f"open '{pdf_path}'"),
                     width=20, height=2).pack(side=tk.RIGHT, padx=5)


# ===================================================================
# MODIFIED FRAME BELOW
# ===================================================================

class AddStudentFrame(tk.Frame):
    def __init__(self, parent, controller: InterviewApp):
        super().__init__(parent, bg="#2c3e50")
        self.controller = controller
        self.cap = None
        self.running = False
        self.preview_label = None
        self._current_frame = None
        self.captured_frames: List = []

        # Main container for padding
        main_container = tk.Frame(self, bg="#2c3e50")
        main_container.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)

        # Header
        header = tk.Frame(main_container, bg="#2c3e50")
        header.pack(fill=tk.X, pady=(0, 30))
        
        tk.Label(header, text="👤 Add New Student", 
                font=("SF Pro Display", 24, "bold"), 
                bg="#2c3e50", fg="#ecf0f1").pack(side=tk.LEFT)
        
        # Back Button (styled)
        back_btn = tk.Button(header, text="← Back", 
                           font=("SF Pro Text", 14, "bold"),
                           bg="#FFB6C1", fg="black",
                           activebackground="#FF91A4", activeforeground="black",
                           relief=tk.FLAT, bd=0, cursor="hand2",
                           highlightthickness=0, width=8, height=1,
                           command=self._back)
        back_btn.pack(side=tk.RIGHT)
        back_btn.bind("<Enter>", lambda e: back_btn.config(bg="#FF91A4"))
        back_btn.bind("<Leave>", lambda e: back_btn.config(bg="#FFB6C1"))

        # Main content area (holds video and form)
        content_frame = tk.Frame(main_container, bg="#34495e", relief=tk.RAISED, bd=2)
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Configure grid for 2-column layout
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=3) # Video side gets more space
        content_frame.grid_columnconfigure(1, weight=2) # Form side

        # --- Left Column: Video Preview ---
        left_frame = tk.Frame(content_frame, bg="#34495e")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        tk.Label(left_frame, text="📷 Camera Preview", 
                font=("SF Pro Text", 16, "bold"), 
                bg="#34495e", fg="#ecf0f1").pack(pady=(0, 10))
        
        self.preview_label = tk.Label(left_frame, bg="black", relief=tk.SUNKEN, bd=2)
        self.preview_label.pack(fill=tk.BOTH, expand=True)

        # --- Right Column: Form & Controls ---
        right_frame = tk.Frame(content_frame, bg="#34495e")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # Form
        form_frame = tk.Frame(right_frame, bg="#34495e")
        form_frame.pack(fill=tk.X, pady=20)

        label_font = ("SF Pro Text", 14)
        entry_font = ("SF Pro Text", 14)
        entry_style = {
            "font": entry_font,
            "bg": "#2c3e50", "fg": "white",
            "insertbackground": "white",
            "bd": 1, "relief": tk.SOLID, "width": 30
        }
        
        tk.Label(form_frame, text="Name:", font=label_font, bg="#34495e", fg="#ecf0f1").grid(row=0, column=0, sticky="e", padx=5, pady=10)
        tk.Label(form_frame, text="Roll No:", font=label_font, bg="#34495e", fg="#ecf0f1").grid(row=1, column=0, sticky="e", padx=5, pady=10)
        tk.Label(form_frame, text="Branch:", font=label_font, bg="#34495e", fg="#ecf0f1").grid(row=2, column=0, sticky="e", padx=5, pady=10)
        
        self.name_var = tk.StringVar()
        self.roll_var = tk.StringVar()
        self.branch_var = tk.StringVar()
        
        tk.Entry(form_frame, textvariable=self.name_var, **entry_style).grid(row=0, column=1, padx=5, pady=10)
        tk.Entry(form_frame, textvariable=self.roll_var, **entry_style).grid(row=1, column=1, padx=5, pady=10)
        tk.Entry(form_frame, textvariable=self.branch_var, **entry_style).grid(row=2, column=1, padx=5, pady=10)

        # Controls
        controls_frame = tk.Frame(right_frame, bg="#34495e")
        controls_frame.pack(fill=tk.X, pady=20, expand=True)
        # Center buttons
        controls_frame.grid_columnconfigure(0, weight=1) 

        self.count_var = tk.StringVar(value="📸 Captured: 0")
        tk.Label(controls_frame, textvariable=self.count_var, 
                 font=("SF Pro Text", 14, "bold"), 
                 bg="#34495e", fg="#f39c12").grid(row=0, column=0, pady=(0, 20))

        # Button styling
        btn_style = {
            "font": ("SF Pro Text", 14, "bold"),
            "width": 20, "height": 2,
            "relief": tk.FLAT, "cursor": "hand2",
            "bd": 0, "highlightthickness": 0,
            "fg": "white"
        }

        # --- Button Creation & Binding ---
        
        # Update button styling to include black text
        btn_style["fg"] = "black"

        # Open Camera Button
        self.cam_btn = tk.Button(controls_frame, text="🔌 Open Camera", 
                                bg="#87CEEB", activebackground="#5DADE2", 
                                command=self._open_camera, **btn_style)
        self.cam_btn.grid(row=1, column=0, pady=7)
        self.cam_btn.bind("<Enter>", lambda e: self.cam_btn.config(bg="#5DADE2"))
        self.cam_btn.bind("<Leave>", lambda e: self.cam_btn.config(bg="#87CEEB"))

        # Capture Button
        self.cap_btn = tk.Button(controls_frame, text="📸 Capture Image", 
                                bg="#90EE90", activebackground="#77DD77",
                                command=self._capture, **btn_style)
        self.cap_btn.grid(row=2, column=0, pady=7)
        self.cap_btn.bind("<Enter>", lambda e: self.cap_btn.config(bg="#77DD77"))
        self.cap_btn.bind("<Leave>", lambda e: self.cap_btn.config(bg="#90EE90"))

        # Clear Button
        self.clr_btn = tk.Button(controls_frame, text="🗑️ Clear Captures", 
                                bg="#FFD700", activebackground="#FFC107",
                                command=self._clear, **btn_style)
        self.clr_btn.grid(row=3, column=0, pady=7)
        self.clr_btn.bind("<Enter>", lambda e: self.clr_btn.config(bg="#FFC107"))
        self.clr_btn.bind("<Leave>", lambda e: self.clr_btn.config(bg="#FFD700"))

        # Save Button
        self.save_btn = tk.Button(controls_frame, text="✅ Save Student", 
                                 bg="#DDA0DD", activebackground="#D8BFD8",
                                 command=self._save, **btn_style)
        self.save_btn.grid(row=4, column=0, pady=(15, 7))
        self.save_btn.bind("<Enter>", lambda e: self.save_btn.config(bg="#D8BFD8"))
        self.save_btn.bind("<Leave>", lambda e: self.save_btn.config(bg="#DDA0DD"))


    def _back(self):
        self._close_camera()
        self.controller.show_frame("HomeFrame")

    def _open_camera(self):
        if self.running:
            return
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Camera Error", "Could not open camera.")
                return
            self.running = True
            self._update_preview()
        except Exception as e:
            messagebox.showerror("Camera Error", f"An error occurred: {e}")

    def _close_camera(self):
        self.running = False
        time.sleep(0.1) # Give the loop time to stop
        if self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None
        # Clear the preview label
        self.preview_label.configure(image=None)
        self.preview_label.imgtk = None

    def _update_preview(self):
        if not self.running or self.cap is None:
            return
        
        try:
            ret, frame = self.cap.read()
            if ret:
                self._current_frame = frame
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb)
                
                # Calculate aspect ratio to fit in label
                lbl_w = self.preview_label.winfo_width()
                lbl_h = self.preview_label.winfo_height()
                
                if lbl_w < 10 or lbl_h < 10: # Label not rendered yet, use default
                    lbl_w, lbl_h = 640, 480
                
                img_w, img_h = img.size
                scale = min(lbl_w / img_w, lbl_h / img_h)
                new_w = int(img_w * scale)
                new_h = int(img_h * scale)
                
                img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                
                imgtk = ImageTk.PhotoImage(image=img)
                self.preview_label.imgtk = imgtk
                self.preview_label.configure(image=imgtk)
            
            self.after(30, self._update_preview)
        
        except Exception as e:
            print(f"Preview update error: {e}")
            if self.running: # Try to recover
                 self.after(100, self._update_preview)

    def _capture(self):
        if self._current_frame is not None:
            self.captured_frames.append(self._current_frame.copy())
            self.count_var.set(f"📸 Captured: {len(self.captured_frames)}")
        else:
            messagebox.showwarning("Capture Error", "Camera is not open or no frame available.")

    def _clear(self):
        self.captured_frames.clear()
        self.count_var.set("📸 Captured: 0")

    def _save(self):
        name = self.name_var.get().strip()
        roll = self.roll_var.get().strip()
        branch = self.branch_var.get().strip()
        
        if not (name and roll and branch):
            messagebox.showerror("Missing Information", "Please fill in Name, Roll No, and Branch.")
            return
        
        if len(self.captured_frames) < 3:
            messagebox.showwarning("More Images Recommended", "Please capture at least 3 images for better recognition.")
            return
        
        try:
            sid = db.add_student(name, roll, branch)
            student = Student(id=sid, name=name, roll=roll, branch=branch)
            auth = FaceAuthenticator()
            added = auth.enroll_frames(student, self.captured_frames)
            
            messagebox.showinfo("Success", f"Student '{name}' added successfully.\n{added} face samples saved.")
            self._clear()
            self.name_var.set("")
            self.roll_var.set("")
            self.branch_var.set("")
            self._back() # Go back to home after successful save
        
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save student: {e}\n\n(Is the roll number already in use?)")