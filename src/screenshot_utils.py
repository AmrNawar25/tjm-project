# src/screenshot_utils.py
import cv2
import numpy as np
import pyautogui
import os
import time
import win32gui
from datetime import datetime

ASSET_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "assets",
    "notepad_icon.png"
)

# -------------------------------------------------------------
# Hide ALL windows (minimize only, never close)
# -------------------------------------------------------------
def hide_all_windows():
    """
    Minimizes all windows safely (does NOT close anything).
    Uses Win + D repeatedly until desktop is visible.
    """
    print("[ACTION] Hiding all windows...")

    # Press Win + D once
    pyautogui.hotkey("win", "d")
    time.sleep(0.7)

    # Ensure we are actually on the desktop
    for _ in range(5):
        win = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(win)

        if title == "" or title == "Program Manager":
            print("[WINDOWS] Desktop now visible.")
            return
        
        # If still not desktop, minimize foreground window
        print(f"[WINDOWS] Still on window: {title} → Minimizing...")
        pyautogui.hotkey("win", "down")
        time.sleep(0.3)

    print("[WINDOWS] Desktop visible.")


# -------------------------------------------------------------
# Detect Notepad icon
# -------------------------------------------------------------
def find_notepad_icon(threshold=0.75):
    hide_all_windows()

    print("[DETECT] Taking screenshot...")
    screenshot = pyautogui.screenshot()
    screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    template = cv2.imread(ASSET_PATH, cv2.IMREAD_COLOR)
    if template is None:
        print(f"[ERROR] Cannot load template at: {ASSET_PATH}")
        return None

    result = cv2.matchTemplate(screenshot_cv, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(result)

    print(f"[DEBUG] Match confidence: {max_val}")

    if max_val < threshold:
        print("[DETECT] Icon not found.")
        return None

    th, tw, _ = template.shape
    center_x = max_loc[0] + tw // 2
    center_y = max_loc[1] + th // 2

    print(f"[DETECT] Icon detected at ({center_x}, {center_y})")
    return (center_x, center_y)


# -------------------------------------------------------------
# Capture annotated screenshot
# -------------------------------------------------------------
def capture_annotated_screenshot(icon_position, description="detection"):
    hide_all_windows()

    screenshot = pyautogui.screenshot()
    screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    if icon_position:
        x, y = icon_position

        cv2.circle(screenshot_cv, (x, y), 25, (0, 255, 0), 3)
        cv2.line(screenshot_cv, (x-40, y), (x+40, y), (0, 255, 0), 2)
        cv2.line(screenshot_cv, (x, y-40), (x, y+40), (0, 255, 0), 2)

        cv2.putText(
            screenshot_cv,
            f"Icon ({x},{y})",
            (x - 100, y - 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    screenshots_dir = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "screenshots"
    )
    os.makedirs(screenshots_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"annotated_{description}_{timestamp}.png"
    filepath = os.path.join(screenshots_dir, filename)

    cv2.imwrite(filepath, screenshot_cv)
    print(f"[SCREENSHOT] Saved: {filename}")

    return filepath


# -------------------------------------------------------------
# Test end-to-end flow
# -------------------------------------------------------------
def test_screenshot():
    print("[TEST] Detecting icon on clean desktop...")
    pos = find_notepad_icon()

    if pos is None:
        print("[TEST ERROR] Icon not detected.")
        return

    print(f"[TEST] Icon detected at {pos}. Capturing screenshot...")
    capture_annotated_screenshot(pos, "auto_detect")


if __name__ == "__main__":
    test_screenshot()
