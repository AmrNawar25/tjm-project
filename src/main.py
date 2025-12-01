# src/main.py
import time
import subprocess
import pyautogui
import os
from grounding import locate_notepad_icon
from api import fetch_posts
from automation import execute_automation_sequence, get_fallback_posts
from screenshot_utils import capture_annotated_screenshot

# Helper pause
def pause(seconds):
    time.sleep(seconds)

# GUARANTEED DESKTOP ACTIVATION (fixes Win+D issues)
def show_desktop():
    # Uses Windows COM automation — ALWAYS works
    subprocess.run(
        'powershell -command "(New-Object -ComObject Shell.Application).MinimizeAll()"',
        shell=True
    )
    pause(1)

    # Click on top-left corner of main monitor
    pyautogui.click(50, 50)
    pause(0.5)

def validate_notepad_launched():
    """
    Simple check - see if any Notepad window appears within 3 seconds
    """
    print("[VALIDATION] Checking if Notepad opened...")
    
    # Wait up to 3 seconds for Notepad to appear
    for i in range(6):  # Check 6 times (0.5s each = 3 seconds total)
        time.sleep(0.5)
        
        # Look for windows with "Notepad" in the title
        notepad_windows = pyautogui.getWindowsWithTitle('Notepad')
        
        if notepad_windows:
            print("[SUCCESS] Notepad is running!")
            return True
    
    print("[FAIL] Notepad didn't open after clicking")
    return False

# Create folder for saved notes
SAVE_FOLDER = os.path.join(os.path.expanduser("~"), "Desktop", "TJM_Notes")
os.makedirs(SAVE_FOLDER, exist_ok=True)

def get_unique_filename(post_id):
    """
    Generate a unique filename to avoid overwriting existing files
    Returns: full path like "post_1.txt", "post_1_1.txt", "post_1_2.txt", etc.
    """
    base_filename = f"post_{post_id}.txt"
    full_path = os.path.join(SAVE_FOLDER, base_filename)
    
    # If file doesn't exist, use the original name
    if not os.path.exists(full_path):
        return full_path
    
    # If file exists, find the next available number
    counter = 1
    while True:
        new_filename = f"post_{post_id}_{counter}.txt"
        new_full_path = os.path.join(SAVE_FOLDER, new_filename)
        if not os.path.exists(new_full_path):
            return new_full_path
        counter += 1

# Open Notepad by double-clicking the desktop icon
def open_notepad(icon_x, icon_y):
    pyautogui.doubleClick(icon_x, icon_y)
    pause(1.2)

# Type into Notepad
def type_into_notepad(text):
    pyautogui.write(text, interval=0.03)
    pause(0.4)

# Save the file in Desktop/TJM_Notes with unique filename
def save_notepad_file(post_id):
    # Get unique filename to avoid conflicts
    path = get_unique_filename(post_id)
    filename = os.path.basename(path)
    
    print(f"[INFO] Saving as: {filename}")

    pyautogui.hotkey("ctrl", "s")
    pause(1)

    # Type the full path
    pyautogui.write(path)
    pause(0.5)

    pyautogui.press("enter")
    pause(1)
    
    return filename

# Close Notepad
def close_notepad():
    pyautogui.hotkey("alt", "f4")
    pause(0.5)

# Clean up old files to prevent too many files accumulating
def cleanup_old_files(max_files=20):
    """
    Keep only the most recent files to prevent the folder from getting too large
    """
    try:
        if not os.path.exists(SAVE_FOLDER):
            return
        
        # Get all post files sorted by modification time
        files = []
        for f in os.listdir(SAVE_FOLDER):
            if f.startswith("post_") and f.endswith(".txt"):
                file_path = os.path.join(SAVE_FOLDER, f)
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

# Main Workflow
def run_workflow():
    print("\n[INFO] Starting automation workflow.\n")
    
    # GRACEFUL DEGRADATION: Try API, fallback to samples if failed
    try:
        posts = fetch_posts()
        print("[SUCCESS] Loaded posts from API")
    except Exception as e:
        print(f"[WARNING] Could not fetch from API: {e}")
        print("[INFO] Using fallback sample posts")
        posts = get_fallback_posts()
    
    for post in posts:
        pid = post["id"]
        title = post["title"]
        body = post["body"]
        text = f"Title: {title}\n\n{body}"

        print(f"[INFO] Processing post id={pid}")

        # -------- Desktop visible --------
        show_desktop()

        # -------- Locate Notepad icon --------
        max_attempts = 3
        icon_pos = None

        for attempt in range(1, max_attempts + 1):
            print(f"[INFO] Grounding attempt {attempt}/{max_attempts}")
            result = locate_notepad_icon()

            if result:
                x, y, confidence = result
                icon_pos = (x, y)
                print(f"[SUCCESS] Icon found at ({x}, {y}) with confidence: {confidence:.3f}")
                
                # Capture annotated screenshot
                capture_annotated_screenshot((x, y), f"post_{pid}")
                break

            print("[WARNING] Icon not found. Retrying in 1 s")
            pause(1)

        if not icon_pos:
            print("[FAIL] Icon could not be located after retries.")
            print("[ERROR] Could not find Notepad icon. Skipping this post.\n")
            continue

        x, y = icon_pos

        # -------- Open Notepad --------
        print("[INFO] Opening Notepad...")
        open_notepad(x, y)

        # -------- Validate Notepad launched --------
        if not validate_notepad_launched():
            print("[ERROR] Notepad failed to launch. Skipping this post.\n")
            continue

        # -------- Type text --------
        print("[INFO] Typing post content...")
        type_into_notepad(text)

        # -------- Save file --------
        print("[INFO] Saving file...")
        saved_filename = save_notepad_file(pid)
        print(f"[SUCCESS] Saved as: {saved_filename}")

        # -------- Close Notepad --------
        print("[INFO] Closing Notepad...")
        close_notepad()

        print(f"[SUCCESS] Completed post {pid}\n")

    # Cleanup old files after processing all posts
    cleanup_old_files()
    
    print("\n[INFO] Workflow finished.\n")


# Run
if __name__ == "__main__":
    run_workflow()