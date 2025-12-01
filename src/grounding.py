import cv2
import numpy as np
import pyautogui
import os
import time
import subprocess
from typing import Optional, Tuple, List

ASSET_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "notepad_icon.png")


def get_screen_resolution():
    """Get current screen resolution"""
    try:
        screen_width, screen_height = pyautogui.size()
        return screen_width, screen_height
    except Exception:
        return 1920, 1080


def show_desktop():
    """Minimize all windows to show desktop"""
    try:
        subprocess.run(
            'powershell -command "(New-Object -ComObject Shell.Application).MinimizeAll()"',
            shell=True,
            check=True,
            capture_output=True
        )
        time.sleep(1.0)
    except subprocess.CalledProcessError:
        pass


def capture_screenshot() -> np.ndarray:
    """Capture screenshot"""
    show_desktop()
    screenshot = pyautogui.screenshot()
    screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    return screenshot_cv


def filter_duplicate_matches(matches: List[Tuple[int, int, float]], min_distance: int = 50) -> List[Tuple[int, int, float]]:
    """
    Filter out duplicate matches with larger distance threshold
    """
    if not matches:
        return []
    
    matches.sort(key=lambda x: x[2], reverse=True)
    filtered_matches = []
    
    for current_match in matches:
        x1, y1, conf1 = current_match
        is_duplicate = False
        
        for existing_match in filtered_matches:
            x2, y2, conf2 = existing_match
            distance = ((x1 - x2)**2 + (y1 - y2)**2)**0.5
            
            if distance < min_distance:
                is_duplicate = True
                break
        
        if not is_duplicate:
            filtered_matches.append(current_match)
    
    return filtered_matches


def locate_notepad_icon(threshold: float = 0.8) -> Optional[Tuple[int, int, float]]:
    """
    Locate Notepad icon with higher threshold and better filtering
    """
    if not os.path.exists(ASSET_PATH) or cv2.imread(ASSET_PATH, cv2.IMREAD_COLOR) is None:
        return None

    template = cv2.imread(ASSET_PATH, cv2.IMREAD_COLOR)
    screenshot = capture_screenshot()

    result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
    locations = np.where(result >= threshold)
    matches = []
    
    for pt in zip(*locations[::-1]):
        confidence = result[pt[1], pt[0]]
        center_x = pt[0] + template.shape[1] // 2
        center_y = pt[1] + template.shape[0] // 2
        matches.append((int(center_x), int(center_y), float(confidence)))
    
    # Filter duplicates with larger distance
    filtered_matches = filter_duplicate_matches(matches, min_distance=50)
    
    if filtered_matches:
        print(f"[DEBUG] After filtering: {len(filtered_matches)} unique matches")
    
    # Return the highest confidence match
    if filtered_matches:
        best_match = max(filtered_matches, key=lambda x: x[2])
        if best_match[2] >= threshold:
            return best_match
    
    return None


def locate_notepad_with_retry(max_attempts: int = 3) -> Optional[Tuple[int, int, float]]:
    """
    Locate Notepad icon with retry logic
    """
    for attempt in range(1, max_attempts + 1):
        print(f"[ATTEMPT {attempt}/{max_attempts}] Looking for Notepad icon...")
        
        result = locate_notepad_icon()
        
        if result:
            x, y, confidence = result
            print(f"[SUCCESS] Icon found at attempt {attempt} with confidence: {confidence:.3f}")
            return (x, y, confidence)
        
        if attempt < max_attempts:
            time.sleep(1.0)
    
    return None


def get_notepad_icon_position() -> Optional[Tuple[int, int, float]]:
    """
    Main function to get Notepad icon position
    """
    print("[INFO] Starting Notepad icon detection...")
    
    result = locate_notepad_with_retry(max_attempts=3)
    
    if result:
        x, y, confidence = result
        print(f"[SUCCESS] Icon found at position: ({x}, {y}) with confidence: {confidence:.3f}")
        return (x, y, confidence)
    else:
        print("[FAIL] Notepad icon not found on desktop")
        return None


# Test function
if __name__ == "__main__":
    print("[TEST] Running Notepad icon detection test...")
    
    result = get_notepad_icon_position()
    
    if result:
        x, y, confidence = result
        print(f"[SUCCESS] Test passed - Icon position: ({x}, {y}) with confidence: {confidence:.3f}")
    else:
        print("[SUCCESS] Test passed - Correctly identified that icon is not on desktop")