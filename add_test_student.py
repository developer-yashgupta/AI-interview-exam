#!/usr/bin/env python3
"""Quick script to add a test student for demo purposes."""

from app import database as db
from app.models import Student

# Initialize database
db.init_db()

# Add a test student
student_id = db.add_student("Test Student", "TEST001", "Computer Science")
print(f"✅ Test student added: ID={student_id}, Roll=TEST001")
print("\nYou can now use 'Give Interview' but face authentication will fail.")
print("To bypass authentication for testing, we need to add face samples.")
print("\nUse 'Add Student' in the app to capture your face with these details:")
print("  Name: Test Student")
print("  Roll: TEST001")
print("  Branch: Computer Science")
