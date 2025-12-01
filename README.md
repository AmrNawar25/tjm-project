# Vision-Based Desktop Automation with Dynamic Icon Grounding

A Python application that uses computer vision to dynamically locate and interact with desktop icons on Windows.

## Features
- Dynamic Notepad icon detection using template matching
- Automated post creation from JSONPlaceholder API
- Robust error handling and graceful degradation
- Annotated screenshot generation
- Windows 10/11 compatibility at 1920x1080 resolution

## Setup
1. Create a Notepad shortcut on your desktop
2. Install dependencies: `pip install -r requirements.txt` or `uv sync`
3. Run: `python src/main.py`

## Requirements
- Python 3.11+
- Windows 10/11
- 1920x1080 resolution