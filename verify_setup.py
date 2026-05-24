import sys
import os

def verify():
    print("==================================================")
    print(" Neural Glide - Virtual Mouse Verification Script")
    print("==================================================")
    
    errors = 0
    
    # 1. Check Python version
    print(f"[INFO] Python Version: {sys.version}")
    
    # 2. Check OpenCV
    try:
        import cv2
        print(f"[SUCCESS] OpenCV is installed! Version: {cv2.__version__}")
    except ImportError as e:
        print(f"[ERROR] OpenCV import failed: {e}")
        errors += 1
        
    # 3. Check MediaPipe
    try:
        import mediapipe as mp
        print(f"[SUCCESS] MediaPipe is installed! Version: {mp.__version__}")
    except ImportError as e:
        print(f"[ERROR] MediaPipe import failed: {e}")
        errors += 1
        
    # 4. Check PyAutoGUI
    try:
        import pyautogui
        w, h = pyautogui.size()
        print(f"[SUCCESS] PyAutoGUI is installed! Screen size detected: {w}x{h}")
    except ImportError as e:
        print(f"[ERROR] PyAutoGUI import failed: {e}")
        errors += 1
        
    # 5. Check CustomTkinter
    try:
        import customtkinter as ctk
        print(f"[SUCCESS] CustomTkinter is installed! Version: {ctk.__version__}")
    except ImportError as e:
        print(f"[ERROR] CustomTkinter import failed: {e}")
        errors += 1
        
    # 6. Check NumPy
    try:
        import numpy as np
        print(f"[SUCCESS] NumPy is installed! Version: {np.__version__}")
    except ImportError as e:
        print(f"[ERROR] NumPy import failed: {e}")
        errors += 1

    # 7. Check Webcam Access
    if errors == 0:
        print("\n[INFO] Testing Webcam Access...")
        try:
            cap = cv2.VideoCapture(0)
            if cap is not None and cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    h, w, _ = frame.shape
                    print(f"[SUCCESS] Default Webcam (Index 0) detected and reading successfully! Resolution: {w}x{h}")
                else:
                    print("[WARNING] Webcam opened but failed to capture a frame. Might be in use by another app.")
                cap.release()
            else:
                print("[WARNING] Could not open default Webcam (Index 0). Please ensure your camera is plugged in.")
        except Exception as e:
            print(f"[WARNING] Webcam diagnostic encountered an error: {e}")
            
    print("==================================================")
    if errors == 0:
        print("[STATUS] ALL SYSTEMS GO! You are ready to launch Neural Glide.")
        print("Run 'python main.py' to start the application.")
        return True
    else:
        print(f"[STATUS] Setup verification FAILED with {errors} error(s). Please install missing requirements.")
        return False

if __name__ == "__main__":
    verify()
