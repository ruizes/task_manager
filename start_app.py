#!/usr/bin/env python3
"""
Simple startup script to run the Task Manager application
"""
import os
import sys

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Starting Task Manager Pro...")
print(f"Python version: {sys.version}")

try:
    import tkinter as tk
    print("✓ tkinter is available")
except ImportError as e:
    print(f"✗ Failed to import tkinter: {e}")
    sys.exit(1)

try:
    from main import main
    print("✓ Application modules imported successfully")
    print("\nLaunching application...")
    main()
except Exception as e:
    print(f"\n✗ Application failed to start: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
