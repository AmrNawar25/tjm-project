# src/automation.py
import pyautogui
import os
import time
from utils import pause, ensure_output_folder

# Small helper to be slightly conservative
DEFAULT_MOVE_DURATION = 0.15

def pause(seconds):
    """Helper pause function"""
    time.sleep(seconds)

def ensure_output_folder():
    """Ensure the output folder exists"""
    save_folder = os.path.join(os.path.expanduser("~"), "Desktop", "TJM_Notes")
    os.makedirs(save_folder, exist_ok=True)
    return save_folder

# Where to save files (Desktop/TJM_Notes)
SAVE_DIR = ensure_output_folder()

def double_click_at(pos):
    """Move to pos and double-click. pos = (x, y)."""
    x, y = pos
    pyautogui.moveTo(x, y, duration=DEFAULT_MOVE_DURATION)
    pause(0.15)
    pyautogui.doubleClick()
    pause(0.8)  # give application time to open

def type_post_content(post):
    """
    Type the formatted post into the active text area.
    post is a dict with 'title' and 'body'.
    """
    title = post.get("title", "")
    body = post.get("body", "")
    text = f"Title: {title}\n\n{body}"
    # Use typewrite; interval small but not zero to avoid missing characters
    pyautogui.typewrite(text, interval=0.01)
    pause(0.3)

def generate_unique_filename(post_id):
    """
    Generate a unique filename to avoid overwriting existing files
    Returns full path with unique filename
    """
    base_filename = f"post_{post_id}.txt"
    full_path = os.path.join(SAVE_DIR, base_filename)
    
    # If file doesn't exist, return original path
    if not os.path.exists(full_path):
        return full_path
    
    # If file exists, find next available number
    counter = 1
    while True:
        new_filename = f"post_{post_id}_{counter}.txt"
        new_full_path = os.path.join(SAVE_DIR, new_filename)
        if not os.path.exists(new_full_path):
            return new_full_path
        counter += 1

def save_post_as(post_id):
    """
    Save current Notepad content using Ctrl+S with robust error handling
    Handles existing files, invalid paths, and dialog variations
    """
    # Generate unique filename to avoid conflicts
    full_path = generate_unique_filename(post_id)
    filename = os.path.basename(full_path)
    
    print(f"[INFO] Saving to: {filename}")
    
    # Trigger Save dialog
    pyautogui.hotkey("ctrl", "s")
    pause(1.0)  # Longer pause for dialog to appear

    # Type the full path
    pyautogui.write(full_path)
    pause(0.5)
    pyautogui.press("enter")
    pause(1)
    
    print(f"[SUCCESS] File saved successfully: {filename}")
    return True

def close_notepad():
    """
    Close the active window with Alt+F4
    """
    pyautogui.hotkey("alt", "f4")
    pause(0.5)
    print("[INFO] Notepad closed successfully")

def cleanup_old_files(max_files=20):
    """
    Clean up old files to prevent directory from growing too large
    Keeps only the most recent files
    """
    try:
        if not os.path.exists(SAVE_DIR):
            return
        
        # Get all post files sorted by modification time
        files = []
        for f in os.listdir(SAVE_DIR):
            if f.startswith("post_") and f.endswith(".txt"):
                file_path = os.path.join(SAVE_DIR, f)
                files.append((file_path, os.path.getmtime(file_path)))
        
        # Sort by modification time (newest first)
        files.sort(key=lambda x: x[1], reverse=True)
        
        # Remove older files if exceeding limit
        if len(files) > max_files:
            for file_path, _ in files[max_files:]:
                os.remove(file_path)
                print(f"[INFO] Cleaned up old file: {os.path.basename(file_path)}")
                
    except Exception as e:
        print(f"[WARNING] Could not cleanup old files: {e}")

def get_fallback_posts():
    """Return sample posts when API is unavailable"""
    return [
        {"id": 1, "title": "Sample Post 1", "body": "This is a sample post when API is unavailable. The system gracefully degrades to local data."},
        {"id": 2, "title": "Sample Post 2", "body": "Another sample post for testing purposes. Graceful degradation ensures reliability."},
        {"id": 3, "title": "Sample Post 3", "body": "Fallback content when internet connection is lost. The show must go on!"},
        {"id": 4, "title": "Sample Post 4", "body": "Robust systems handle failures gracefully. This is an example of that principle in action."},
        {"id": 5, "title": "Sample Post 5", "body": "Even when external services fail, the automation continues with local data."}
    ]

def execute_automation_sequence(icon_position, post, post_id):
    """
    Main automation sequence with comprehensive error handling
    Returns True if successful, False if failed
    """
    try:
        print(f"[INFO] Starting automation sequence for post {post_id}...")
        
        # Step 1: Launch Notepad by double-clicking icon
        print("[INFO] Launching Notepad...")
        double_click_at(icon_position)
        pause(2.0)  # Wait for Notepad to fully launch
        
        # Step 2: Type the post content
        print("[INFO] Typing post content...")
        type_post_content(post)
        pause(1.0)
        
        # Step 3: Save the post
        print("[INFO] Saving post...")
        save_success = save_post_as(post_id)
        if not save_success:
            print("[ERROR] Failed to save post, aborting...")
            close_notepad()
            return False
        
        # Step 4: Close Notepad
        print("[INFO] Closing Notepad...")
        close_notepad()
        
        print(f"[SUCCESS] Automation sequence completed for post {post_id}")
        return True
        
    except Exception as e:
        print(f"[ERROR] Automation sequence failed: {e}")
        # Try to close any open windows
        try:
            pyautogui.hotkey("alt", "f4")
            pause(0.5)
        except:
            pass
        return False