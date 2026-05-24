# Neural Glide - Virtual Gesture Mouse 🖱️✨

Neural Glide is a premium, real-time virtual mouse application that controls your operating system's cursor and actions entirely using hand gestures captured through your webcam. Built with **Google MediaPipe Hands** for state-of-the-art hand tracking and **CustomTkinter** for a gorgeous dark-themed control center dashboard.

---

## 🌟 Key Features

- **Double Exponential Smoothing**: Absolute butter-smooth cursor motion with zero jitter.
- **Active Control Zone**: A comfortable bounding box mapped directly to your screen coordinates, reducing physical arm fatigue.
- **Dynamic Clicks & Drag**: Natural finger pinch gestures that support click, double click, right-click, and full hold drag-and-drop.
- **Smart Scrolling**: A virtual scroll wheel mapped to dual finger movement.
- **Proximity Normalization**: Normalized coordinate mapping that automatically scales to how far your hand is from the webcam.
- **Interactive Control Center**: Real-time performance monitors, webcam stream overlays, customizable pointer speeds, and smoothing sliders.
- **Keyboard Ergonomic Pause**: Spread all 5 fingers open wide to pause pointer tracking, allowing you to type or talk normally. Simply close your hand into a fist to resume control!

---

## 👆 Quick Gesture Reference

| Gesture | Icon | Action Description |
| :--- | :---: | :--- |
| **Move Cursor** | 👆 | Raise your **Index finger** only. Move it around to position the mouse pointer. |
| **Left Click & Drag** | 👌 | Pinch your **Thumb and Index** finger tips together. Hold the pinch to drag-and-drop. |
| **Right Click** | ✌️ | Pinch your **Thumb and Middle** finger tips together. |
| **Double Click** | 👌³ | Pinch your **Thumb and Ring** finger tips together. |
| **Scroll Mode** | 📜 | Raise both **Index and Middle** fingers close to each other. Move them up or down. |
| **Pause Tracking** | ✋ | Spread all **5 fingers** wide. The cursor will lock, enabling normal keyboard typing. |
| **Resume Tracking** | ✊ | Make a tight **Fist** with all fingers closed to resume hand tracking. |

---

## 🛠️ Setup Instructions

Ensure you have Python 3.8+ installed on your system.

1. **Install Dependencies**:
   Open a terminal and install the required Python libraries:
   ```bash
   pip install -r requirements.txt
   ```
   *(Requirements include: `opencv-python`, `mediapipe`, `pyautogui`, `customtkinter`, `numpy`)*

2. **Verify Setup**:
   Run the diagnostics script to check your camera and libraries:
   ```bash
   python verify_setup.py
   ```

3. **Launch Neural Glide**:
   Start the application and dashboard:
   ```bash
   python main.py
   ```

---

## 🎛️ Control Panel Settings

- **Pointer Speed (Sensitivity)**: Controls how fast the mouse moves across your screen relative to your finger movements.
- **Jitter Reduction (Smoothing)**: Sets the exponential smoothing strength. Higher values result in ultra-smooth motion; lower values result in ultra-fast, snappy response times.
- **Webcam Device Input**: Select between multiple connected cameras from the dropdown menu.
- **Toggles**: Individually enable or disable left drag-and-drop and scrolling mapping.

---

## 🔍 Technical Details

- **Smoothing Filter**: `curr_x = (new_x / smoothing) + (prev_x * (1 - 1 / smoothing))`
- **Direct Windows Cursor Hook**: Leverages Windows `user32.SetCursorPos` directly through `ctypes` to bypass Python overhead, achieving absolute zero input lag.
- **Resolution Mapping**: Active interaction frame coordinates `[0.25, 0.75]` inside webcam feed are linear-interpolated into full screen resolutions (e.g. `1920x1080`), ensuring complete corner reachability with small physical hand motions.
