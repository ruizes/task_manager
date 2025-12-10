import sys
print(f"Python version: {sys.version}")

try:
    from models.task import Task
    print("✓ Task model imported successfully")
except Exception as e:
    print(f"✗ Failed to import Task: {e}")
    import traceback
    traceback.print_exc()

try:
    from database import TaskDatabase, DatabaseError
    print("✓ Database imported successfully")
except Exception as e:
    print(f"✗ Failed to import Database: {e}")
    import traceback
    traceback.print_exc()

try:
    from config.settings import Settings
    print("✓ Settings imported successfully")
except Exception as e:
    print(f"✗ Failed to import Settings: {e}")
    import traceback
    traceback.print_exc()

try:
    import tkinter
    print("✓ tkinter imported successfully")
except Exception as e:
    print(f"✗ Failed to import tkinter: {e}")
    import traceback
    traceback.print_exc()