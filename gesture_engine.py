import cv2
import numpy as np
import time
import math
import pyautogui
import ctypes
import threading

# IMPORTANT FIX
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# Configure PyAutoGUI
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0


class GestureEngine(threading.Thread):

    def __init__(self, callback_gui=None):
        super().__init__()

        self.daemon = True
        self.callback_gui = callback_gui
        self.running = False

        self.sensitivity = 1.8
        self.smoothing = 5.0

        self.enable_scroll = True
        self.enable_drag = True

        self.screen_w, self.screen_h = pyautogui.size()

        # MediaPipe Hands
        self.hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

        self.cap = None
        self.camera_index = 0

        self.prev_x = 0
        self.prev_y = 0

        self.left_clicked = False
        self.right_clicked = False
        self.double_clicked = False

        self.scroll_active = False
        self.prev_scroll_y = 0

        self.is_paused = False
        self.active_gesture = "Idle"

        self.fps = 0

    def set_camera(self, source):

        if isinstance(source, str):
            if source.strip().isdigit():
                source = int(source.strip())

        self.camera_index = source

        if self.running and self.cap:
            self.cap.release()
            self.cap = cv2.VideoCapture(self.camera_index)

    def calculate_distance(self, pt1, pt2):
        return math.hypot(pt1.x - pt2.x, pt1.y - pt2.y)

    def move_cursor_to(self, point):

        screen_x = np.interp(point.x, [0.2, 0.8], [0, self.screen_w])
        screen_y = np.interp(point.y, [0.2, 0.8], [0, self.screen_h])

        curr_x = self.prev_x + (screen_x - self.prev_x) / self.smoothing
        curr_y = self.prev_y + (screen_y - self.prev_y) / self.smoothing

        try:
            ctypes.windll.user32.SetCursorPos(int(curr_x), int(curr_y))
        except:
            pyautogui.moveTo(int(curr_x), int(curr_y))

        self.prev_x = curr_x
        self.prev_y = curr_y

    def process_gesture(self, hand_landmarks):

        landmarks = hand_landmarks.landmark

        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]

        index_pip = landmarks[6]
        middle_pip = landmarks[10]
        ring_pip = landmarks[14]

        index_open = index_tip.y < index_pip.y
        middle_open = middle_tip.y < middle_pip.y
        ring_open = ring_tip.y < ring_pip.y

        d_thumb_index = self.calculate_distance(thumb_tip, index_tip)
        d_thumb_middle = self.calculate_distance(thumb_tip, middle_tip)
        d_thumb_ring = self.calculate_distance(thumb_tip, ring_tip)

        # Move cursor
        if index_open:
            self.active_gesture = "Moving Cursor"
            self.move_cursor_to(index_tip)

        # Left click
        if d_thumb_index < 0.05:

            self.active_gesture = "Left Click"

            if not self.left_clicked:

                if self.enable_drag:
                    pyautogui.mouseDown(button="left")
                else:
                    pyautogui.click()

                self.left_clicked = True

        else:

            if self.left_clicked:
                pyautogui.mouseUp(button="left")

            self.left_clicked = False

        # Right click
        if d_thumb_middle < 0.05:

            self.active_gesture = "Right Click"

            if not self.right_clicked:
                pyautogui.click(button="right")
                self.right_clicked = True

        else:
            self.right_clicked = False

        # Double click
        if d_thumb_ring < 0.05:

            self.active_gesture = "Double Click"

            if not self.double_clicked:
                pyautogui.doubleClick()
                self.double_clicked = True

        else:
            self.double_clicked = False

    def run(self):

        self.running = True

        self.cap = cv2.VideoCapture(self.camera_index)

        prev_time = time.time()

        while self.running:

            success, frame = self.cap.read()

            if not success:
                continue

            frame = cv2.flip(frame, 1)

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            results = self.hands.process(rgb_frame)

            self.active_gesture = "Idle"

            if results.multi_hand_landmarks:

                for hand_landmarks in results.multi_hand_landmarks:

                    mp_draw.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS
                    )

                    self.process_gesture(hand_landmarks)

            curr_time = time.time()

            self.fps = 1 / (curr_time - prev_time)

            prev_time = curr_time

            cv2.putText(
                frame,
                f"FPS: {int(self.fps)}",
                (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Gesture: {self.active_gesture}",
                (20, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 0),
                2
            )

            if self.callback_gui:
                self.callback_gui(
                    frame,
                    self.active_gesture,
                    self.fps,
                    self.is_paused
                )

            time.sleep(0.01)

        if self.cap:
            self.cap.release()

    def stop(self):
        self.running = False