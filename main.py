import customtkinter as ctk
import sys
from gesture_engine import GestureEngine
from gui import VirtualMouseGUI

def main():
    print("--------------------------------------------------")
    print(" Neural Glide - Gesture Controlled Virtual Mouse")
    print("--------------------------------------------------")
    print("[SYSTEM] Initializing hand tracking backend engine...")
    
    # 1. Spawn Gesture Control Tracking background Thread
    engine = GestureEngine()
    engine.start()
    
    print("[SYSTEM] Starting premium dashboard interface...")
    # 2. Setup Tkinter UI main thread
    root = ctk.CTk()
    
    # Create the beautiful styling GUI dashboard
    app = VirtualMouseGUI(root, engine)
    
    # 3. Enter UI Main loop
    root.mainloop()
    
    print("[SYSTEM] App exited cleanly. Goodbye!")

if __name__ == "__main__":
    main()
