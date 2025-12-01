# src/utils.py
import time
import os

def pause(seconds=1.0):
    """Simple sleep helper."""
    time.sleep(seconds)

def ensure_output_folder():
    """
    Ensure Desktop/tjm-project exists (where files will be saved).
    Returns the folder path.
    """
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    folder = os.path.join(desktop, "tjm-project")
    if not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)
        print("[INFO] Created folder:", folder)
    return folder
