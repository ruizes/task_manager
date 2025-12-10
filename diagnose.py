#!/usr/bin/env python3
"""
Diagnostic script to check Python environment and file permissions
"""
import os
import sys
import stat

print("=== System Diagnostic ===\n")

# Check Python executable
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")
print(f"Current working directory: {os.getcwd()}")

# Check file permissions
files_to_check = [
    "main.py",
    "database.py",
    "models/task.py",
    "views/main_window.py",
    "config/settings.py"
]

print("\n=== File Checks ===")
for file_path in files_to_check:
    full_path = os.path.join(os.getcwd(), file_path)
    if os.path.exists(full_path):
        file_stat = os.stat(full_path)
        is_readable = bool(file_stat.st_mode & stat.S_IRUSR)
        is_executable = bool(file_stat.st_mode & stat.S_IXUSR)
        print(f"✓ {file_path} exists (readable: {is_readable}, size: {file_stat.st_size} bytes)")
    else:
        print(f"✗ {file_path} does not exist")

# Test basic imports
print("\n=== Import Tests ===")
try:
    import sqlite3
    print("✓ sqlite3 imported successfully")
except Exception as e:
    print(f"✗ sqlite3 failed: {e}")

try:
    import tkinter
    print("✓ tkinter imported successfully")
    root = tkinter.Tk()
    root.withdraw()
    print("✓ tkinter GUI initialized successfully")
except Exception as e:
    print(f"✗ tkinter failed: {e}")
    import traceback
    traceback.print_exc()

# Test direct execution of main module
print("\n=== Testing Main Module Import ===")
try:
    sys.path.insert(0, os.getcwd())
    from main import main
    print("✓ Main module imported successfully")
except Exception as e:
    print(f"✗ Main module import failed: {e}")
    import traceback
    traceback.print_exc()

print("\n=== Diagnostic Complete ===")
