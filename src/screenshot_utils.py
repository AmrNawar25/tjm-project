# src/screenshot_utils.py
import cv2
import numpy as np
import pyautogui
import os
from datetime import datetime

def capture_annotated_screenshot(icon_position, description="detection"):
    """
    Capture screenshot and draw annotation around detected icon
    Returns the file path of saved annotated screenshot
    """
    # Capture screenshot
    screenshot = pyautogui.screenshot()
    screenshot_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    # Draw annotation if icon position is provided
    if icon_position:
        x, y = icon_position
        
        # Draw a green circle at the detection point
        cv2.circle(screenshot_cv, (x, y), 25, (0, 255, 0), 3)  # Green circle
        
        # Draw crosshairs
        cv2.line(screenshot_cv, (x-40, y), (x+40, y), (0, 255, 0), 2)  # Horizontal
        cv2.line(screenshot_cv, (x, y-40), (x, y+40), (0, 255, 0), 2)  # Vertical
        
        # Add text label
        cv2.putText(screenshot_cv, f"Notepad Icon ({x},{y})", 
                   (x-100, y-50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Create screenshots directory
    screenshots_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots")
    os.makedirs(screenshots_dir, exist_ok=True)
    
    # Generate filename with timestamp and description
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"annotated_{description}_{timestamp}.png"
    filepath = os.path.join(screenshots_dir, filename)
    
    # Save the annotated screenshot
    cv2.imwrite(filepath, screenshot_cv)
    print(f"[SCREENSHOT] Saved annotated screenshot: {filename}")
    
    return filepath

def test_screenshot():
    """Test the screenshot function with a known position"""
    # Test with a position (you can change this to where your Notepad icon is)
    test_position = (100, 100)  # Change this to your icon's position
    capture_annotated_screenshot(test_position, "test")
    print("Test screenshot captured!")

if __name__ == "__main__":
    test_screenshot()