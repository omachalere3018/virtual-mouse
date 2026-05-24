import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import messagebox
import threading
import numpy as np

class VirtualMouseGUI:
    def __init__(self, root, engine):
        self.root = root
        self.engine = engine
        
        # Configure window settings
        self.root.title("Neural Glide - Virtual Gesture Mouse")
        self.root.geometry("1100x680")
        self.root.minsize(1000, 600)
        
        # Set modern dark-theme styling
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Theme colors
        self.bg_color = "#121214"
        self.card_color = "#1A1A1E"
        self.accent_color = "#3B82F6"
        self.accent_hover = "#2563EB"
        self.text_color = "#F3F4F6"
        self.subtext_color = "#9CA3AF"
        
        self.root.configure(fg_color=self.bg_color)
        
        # Latest data from background thread (thread-safe variables)
        self.latest_frame = None
        self.latest_gesture = "Idle"
        self.latest_fps = 0.0
        self.latest_paused = False
        self.frame_lock = threading.Lock()
        self.new_frame_available = False
        
        # Set engine callback
        self.engine.callback_gui = self.receive_engine_data
        
        # Build Grid layout: Left Sidebar (width 280), Right Content area
        self.root.grid_columnconfigure(0, weight=0, minsize=280)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
        self.create_sidebar()
        self.create_main_panel()
        
        # Start periodic GUI tick loop
        self.update_tick()
        
        # Set close window handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def receive_engine_data(self, frame, gesture, fps, is_paused):
        """Thread-safe callback from the gesture engine to receive the latest video frames & telemetry."""
        with self.frame_lock:
            self.latest_frame = frame.copy()
            self.latest_gesture = gesture
            self.latest_fps = fps
            self.latest_paused = is_paused
            self.new_frame_available = True

    def create_sidebar(self):
        """Creates the premium side control navigation bar containing gestures list."""
        sidebar = ctk.CTkFrame(self.root, corner_radius=0, fg_color=self.card_color, border_width=1, border_color="#2E2E33")
        sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        
        # Title/Logo
        logo_label = ctk.CTkLabel(sidebar, text="NEURAL GLIDE", font=ctk.CTkFont(family="Inter", size=22, weight="bold"), text_color=self.accent_color)
        logo_label.pack(padx=20, pady=(25, 5), anchor="w")
        
        subtitle_label = ctk.CTkLabel(sidebar, text="Virtual Hand Mouse Engine", font=ctk.CTkFont(family="Inter", size=12), text_color=self.subtext_color)
        subtitle_label.pack(padx=20, pady=(0, 20), anchor="w")
        
        # Divider line
        divider = ctk.CTkFrame(sidebar, height=2, fg_color="#2E2E33")
        divider.pack(fill="x", padx=15, pady=10)
        
        # Gesture Guide title
        guide_title = ctk.CTkLabel(sidebar, text="GESTURE GUIDE", font=ctk.CTkFont(family="Inter", size=13, weight="bold"), text_color=self.text_color)
        guide_title.pack(padx=20, pady=(10, 10), anchor="w")
        
        # Scrollable container for gestures list
        scroll_container = ctk.CTkScrollableFrame(sidebar, fg_color="transparent", height=420)
        scroll_container.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Define modern cards for gestures
        gestures = [
            ("Move Cursor", "Raise index finger & point to move cursor", "👆"),
            ("Left Click/Drag", "Pinch thumb and index finger together", "👌"),
            ("Right Click", "Pinch thumb and middle finger together", "✌️"),
            ("Double Click", "Pinch thumb and ring finger together", "👌³"),
            ("Scroll", "Raise index + middle, move hand up/down", "📜"),
            ("Pause Control", "Spread all 5 fingers open wide", "✋"),
            ("Resume Control", "Fold all fingers in a tight fist", "✊")
        ]
        
        for name, desc, icon in gestures:
            card = ctk.CTkFrame(scroll_container, fg_color="#222226", corner_radius=8, border_width=1, border_color="#2E2E33")
            card.pack(fill="x", pady=6, padx=5)
            
            lbl_title = ctk.CTkLabel(card, text=f"{icon}  {name}", font=ctk.CTkFont(family="Inter", size=13, weight="bold"), text_color=self.text_color)
            lbl_title.pack(anchor="w", padx=10, pady=(6, 2))
            
            lbl_desc = ctk.CTkLabel(card, text=desc, font=ctk.CTkFont(family="Inter", size=11), text_color=self.subtext_color, wraplength=220, justify="left")
            lbl_desc.pack(anchor="w", padx=10, pady=(0, 6))

    def create_main_panel(self):
        """Creates the main interface window showing live camera feed and adjustments."""
        main_panel = ctk.CTkFrame(self.root, corner_radius=0, fg_color="transparent")
        main_panel.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # Configure layout: Column 0: Camera Feed, Column 1: Controls
        main_panel.grid_columnconfigure(0, weight=3)
        main_panel.grid_columnconfigure(1, weight=2)
        main_panel.grid_rowconfigure(0, weight=1)
        
        # LEFT FRAME: Live Web Cam Screen Box
        cam_frame = ctk.CTkFrame(main_panel, fg_color=self.card_color, corner_radius=12, border_width=1, border_color="#2E2E33")
        cam_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)
        cam_frame.grid_rowconfigure(0, weight=0) # Title
        cam_frame.grid_rowconfigure(1, weight=1) # Video
        cam_frame.grid_rowconfigure(2, weight=0) # Telemetry indicators
        
        # Header for Webcam Panel
        cam_header = ctk.CTkLabel(cam_frame, text="Live Vision Capture Feed", font=ctk.CTkFont(family="Inter", size=16, weight="bold"), text_color=self.text_color)
        cam_header.grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        # Video placeholder canvas
        self.video_canvas = ctk.CTkLabel(cam_frame, text="Camera starting...", font=ctk.CTkFont(size=14), text_color=self.subtext_color, fg_color="#0F0F11")
        self.video_canvas.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 15))
        
        # Telemetry panel below video
        telemetry_frame = ctk.CTkFrame(cam_frame, fg_color="transparent")
        telemetry_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 15))
        telemetry_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # FPS Indicator
        self.lbl_fps = ctk.CTkLabel(telemetry_frame, text="FPS: --.-", font=ctk.CTkFont(size=13, weight="bold"), text_color="#10B981")
        self.lbl_fps.grid(row=0, column=0, sticky="w")
        
        # Gesture telemetry
        self.lbl_gesture = ctk.CTkLabel(telemetry_frame, text="Active Gesture: Idle", font=ctk.CTkFont(size=13, weight="bold"), text_color=self.accent_color)
        self.lbl_gesture.grid(row=0, column=1, sticky="nsew")
        
        # Tracking Status
        self.lbl_status = ctk.CTkLabel(telemetry_frame, text="Engine Status: Active", font=ctk.CTkFont(size=13, weight="bold"), text_color="#EF4444")
        self.lbl_status.grid(row=0, column=2, sticky="e")
        
        # RIGHT FRAME: Adjustments Control Settings Center
        controls_frame = ctk.CTkScrollableFrame(main_panel, fg_color=self.card_color, corner_radius=12, border_width=1, border_color="#2E2E33")
        controls_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=0)
        
        # Control Header
        ctrl_header = ctk.CTkLabel(controls_frame, text="System Tuning & Controls", font=ctk.CTkFont(family="Inter", size=18, weight="bold"), text_color=self.text_color)
        ctrl_header.pack(anchor="w", padx=15, pady=(15, 20))
        
        # Quick Switch Start/Stop tracking Engine
        self.btn_toggle_engine = ctk.CTkButton(
            controls_frame, 
            text="Stop Gesture Engine", 
            fg_color="#EF4444", 
            hover_color="#DC2626", 
            height=40,
            font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
            command=self.toggle_tracking_engine
        )
        self.btn_toggle_engine.pack(fill="x", padx=15, pady=(0, 20))
        
        # Sliders divider/header
        lbl_sliders = ctk.CTkLabel(controls_frame, text="SENSITIVITY & SMOOTHING", font=ctk.CTkFont(size=11, weight="bold"), text_color=self.subtext_color)
        lbl_sliders.pack(anchor="w", padx=15, pady=(5, 5))
        
        # Sensitivity Slider
        sens_card = ctk.CTkFrame(controls_frame, fg_color="#222226", corner_radius=10, border_width=1, border_color="#2E2E33")
        sens_card.pack(fill="x", padx=15, pady=8)
        
        self.lbl_sens_val = ctk.CTkLabel(sens_card, text=f"Pointer Speed (Sensitivity): {self.engine.sensitivity:.1f}x", font=ctk.CTkFont(size=12, weight="bold"), text_color=self.text_color)
        self.lbl_sens_val.pack(anchor="w", padx=15, pady=(10, 2))
        
        self.slider_sens = ctk.CTkSlider(sens_card, from_=0.5, to=4.0, number_of_steps=35, command=self.on_sensitivity_change)
        self.slider_sens.set(self.engine.sensitivity)
        self.slider_sens.pack(fill="x", padx=15, pady=(5, 12))
        
        # Smoothing Slider
        smooth_card = ctk.CTkFrame(controls_frame, fg_color="#222226", corner_radius=10, border_width=1, border_color="#2E2E33")
        smooth_card.pack(fill="x", padx=15, pady=8)
        
        self.lbl_smooth_val = ctk.CTkLabel(smooth_card, text=f"Jitter Reduction (Smoothing): {self.engine.smoothing:.1f}", font=ctk.CTkFont(size=12, weight="bold"), text_color=self.text_color)
        self.lbl_smooth_val.pack(anchor="w", padx=15, pady=(10, 2))
        
        self.slider_smooth = ctk.CTkSlider(smooth_card, from_=1.0, to=15.0, number_of_steps=14, command=self.on_smoothing_change)
        self.slider_smooth.set(self.engine.smoothing)
        self.slider_smooth.pack(fill="x", padx=15, pady=(5, 12))
        
        # Features Divider
        lbl_features = ctk.CTkLabel(controls_frame, text="INTERACTION PREFERENCES", font=ctk.CTkFont(size=11, weight="bold"), text_color=self.subtext_color)
        lbl_features.pack(anchor="w", padx=15, pady=(15, 5))
        
        # Drag Toggles
        features_card = ctk.CTkFrame(controls_frame, fg_color="#222226", corner_radius=10, border_width=1, border_color="#2E2E33")
        features_card.pack(fill="x", padx=15, pady=8)
        
        self.switch_drag = ctk.CTkSwitch(
            features_card, 
            text="Enable Left Drag & Drop", 
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.on_drag_toggle
        )
        self.switch_drag.select() if self.engine.enable_drag else self.switch_drag.deselect()
        self.switch_drag.pack(anchor="w", padx=20, pady=12)
        
        # Scroll Toggles
        self.switch_scroll = ctk.CTkSwitch(
            features_card, 
            text="Enable Scroll Hand Gesture", 
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.on_scroll_toggle
        )
        self.switch_scroll.select() if self.engine.enable_scroll else self.switch_scroll.deselect()
        self.switch_scroll.pack(anchor="w", padx=20, pady=(0, 12))
        
        # Camera Choice Combobox
        lbl_hardware = ctk.CTkLabel(controls_frame, text="HARDWARE SETUP", font=ctk.CTkFont(size=11, weight="bold"), text_color=self.subtext_color)
        lbl_hardware.pack(anchor="w", padx=15, pady=(15, 5))
        
        hw_card = ctk.CTkFrame(controls_frame, fg_color="#222226", corner_radius=10, border_width=1, border_color="#2E2E33")
        hw_card.pack(fill="x", padx=15, pady=8)
        
        lbl_cam = ctk.CTkLabel(hw_card, text="Webcam Device Input", font=ctk.CTkFont(size=12, weight="bold"), text_color=self.text_color)
        lbl_cam.pack(anchor="w", padx=15, pady=(10, 2))
        
        self.cam_combo = ctk.CTkComboBox(hw_card, values=["Camera 0 (Default)", "Camera 1", "Camera 2"], command=self.on_camera_change)
        self.cam_combo.set("Camera 0 (Default)")
        self.cam_combo.pack(fill="x", padx=15, pady=(0, 10))

        # Custom Stream URL (For Phone cameras)
        lbl_custom = ctk.CTkLabel(hw_card, text="Or Connect Phone Camera (IP Stream URL)", font=ctk.CTkFont(size=11, weight="bold"), text_color=self.subtext_color)
        lbl_custom.pack(anchor="w", padx=15, pady=(5, 2))
        
        self.entry_ip = ctk.CTkEntry(hw_card, placeholder_text="e.g. http://192.168.1.50:8080/video", font=ctk.CTkFont(size=11))
        self.entry_ip.pack(fill="x", padx=15, pady=(0, 10))
        
        self.btn_connect_ip = ctk.CTkButton(
            hw_card, 
            text="Connect IP Camera / Phone", 
            height=28,
            font=ctk.CTkFont(family="Inter", size=12, weight="bold"),
            command=self.on_ip_camera_connect
        )
        self.btn_connect_ip.pack(fill="x", padx=15, pady=(0, 15))

    # Control callbacks
    def on_sensitivity_change(self, value):
        self.engine.sensitivity = float(value)
        self.lbl_sens_val.configure(text=f"Pointer Speed (Sensitivity): {self.engine.sensitivity:.1f}x")

    def on_smoothing_change(self, value):
        self.engine.smoothing = float(value)
        self.lbl_smooth_val.configure(text=f"Jitter Reduction (Smoothing): {self.engine.smoothing:.1f}")

    def on_drag_toggle(self):
        self.engine.enable_drag = self.switch_drag.get() == 1

    def on_scroll_toggle(self):
        self.engine.enable_scroll = self.switch_scroll.get() == 1

    def on_camera_change(self, value):
        index = 0
        if "1" in value:
            index = 1
        elif "2" in value:
            index = 2
        self.engine.set_camera(index)

    def on_ip_camera_connect(self):
        url = self.entry_ip.get().strip()
        if url:
            self.engine.set_camera(url)
            self.cam_combo.set("Custom IP Stream")

    def toggle_tracking_engine(self):
        """Toggles the execution running state of the background tracking thread."""
        if self.engine.running:
            # Stop the engine
            self.engine.stop()
            self.btn_toggle_engine.configure(text="Start Gesture Engine", fg_color=self.accent_color, hover_color=self.accent_hover)
            self.video_canvas.configure(image="", text="Gesture Engine Offline. Press Start.")
            self.lbl_status.configure(text="Engine Status: Idle", text_color=self.subtext_color)
            self.lbl_fps.configure(text="FPS: --.-")
            self.lbl_gesture.configure(text="Active Gesture: Offline")
        else:
            # Recreate/Restart the engine thread
            from gesture_engine import GestureEngine
            # Create a brand new engine instance since threads cannot be restarted
            new_engine = GestureEngine()
            new_engine.sensitivity = self.engine.sensitivity
            new_engine.smoothing = self.engine.smoothing
            new_engine.enable_drag = self.engine.enable_drag
            new_engine.enable_scroll = self.engine.enable_scroll
            new_engine.camera_index = self.engine.camera_index
            
            # Switch GUI over to new engine
            self.engine = new_engine
            self.engine.callback_gui = self.receive_engine_data
            self.engine.start()
            
            self.btn_toggle_engine.configure(text="Stop Gesture Engine", fg_color="#EF4444", hover_color="#DC2626")
            self.lbl_status.configure(text="Engine Status: Active", text_color="#10B981")

    def update_tick(self):
        """Main Tkinter polling loop run every ~16ms (60 FPS) to safely update frames from background thread."""
        if self.engine.running:
            frame_to_draw = None
            gesture = "Idle"
            fps = 0.0
            paused = False
            
            # Thread safe acquisition of current frame and statistics
            with self.frame_lock:
                if self.new_frame_available:
                    frame_to_draw = self.latest_frame
                    gesture = self.latest_gesture
                    fps = self.latest_fps
                    paused = self.latest_paused
                    self.new_frame_available = False
            
            if frame_to_draw is not None:
                # Update text telemetry indicators
                self.lbl_fps.configure(text=f"FPS: {fps:.1f}")
                self.lbl_gesture.configure(text=f"Active Gesture: {gesture}")
                
                status_text = "Engine Status: Paused" if paused else "Engine Status: Active"
                status_color = "#F59E0B" if paused else "#10B981"
                self.lbl_status.configure(text=status_text, text_color=status_color)
                
                # Resize OpenCV frame for the GUI widget space
                widget_w = max(self.video_canvas.winfo_width(), 100)
                widget_h = max(self.video_canvas.winfo_height(), 100)
                
                # If window size hasn't settled yet, default to standard resolution ratios
                if widget_w < 200 or widget_h < 200:
                    widget_w, widget_h = 580, 420
                
                # Convert frame from OpenCV (BGR) to PIL (RGB)
                rgb_image = cv2.cvtColor(frame_to_draw, cv2.COLOR_BGR2RGB)
                
                # Fit image cleanly inside display frame keeping ratio
                h, w, c = rgb_image.shape
                aspect_ratio = w / h
                
                # Target dimensions fitting aspect ratio
                if widget_w / aspect_ratio <= widget_h:
                    new_w = widget_w
                    new_h = int(widget_w / aspect_ratio)
                else:
                    new_h = widget_h
                    new_w = int(widget_h * aspect_ratio)
                
                pil_image = Image.fromarray(rgb_image)
                pil_image = pil_image.resize((new_w, new_h), Image.Resampling.LANCZOS)
                
                photo_image = ImageTk.PhotoImage(pil_image)
                
                self.video_canvas.configure(image=photo_image, text="")
                self.video_canvas.image = photo_image # keep reference to prevent GC garbage collection
                
        # Register next update tick
        self.root.after(16, self.update_tick)

    def on_closing(self):
        """Safely stops threads and releases hardware captures when application is shut down."""
        if messagebox.askokcancel("Quit", "Do you want to exit Neural Glide?"):
            self.engine.stop()
            # Wait a small period for the webcam thread to release resources cleanly
            self.root.after(300, self.root.destroy)
