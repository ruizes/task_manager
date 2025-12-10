#!/usr/bin/env python3
import sys
import tkinter as tk

print(f"Python version: {sys.version}")
print(f"Python executable: {sys.executable}")

# Test tkinter
try:
    root = tk.Tk()
    root.withdraw()
    print("tkinter is available")
except Exception as e:
    print(f"tkinter error: {e}")

# Test imports
print("\nTesting imports:")
try:
    from models.task import Task
    print("Task model imported successfully")
except Exception as e:
    print(f"Task import error: {e}")

try:
    from database import TaskDatabase
    print("Database imported successfully")
except Exception as e:
    print(f"Database import error: {e}")

print("\nAll tests completed")