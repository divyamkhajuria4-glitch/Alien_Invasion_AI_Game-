import threading
import time
import pygame

# Dynamic import checks to ensure we do not crash if libraries are missing
CV2_AVAILABLE = False
MEDIAPIPE_AVAILABLE = False

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    pass

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    pass

class CVController:
    """Uses OpenCV and MediaPipe Hand Landmark detection in a background thread for gesture controls."""
    def __init__(self, ai_settings):
        self.settings = ai_settings
        self.running = False
        self.cap = None
        self.thread = None
        
        # Output controls shared with game functions
        self.move_left = False
        self.move_right = False
        self.fire = False
        
        # Frame capture for Pygame overlay
        self.webcam_frame = None
        self.frame_width = 160
        self.frame_height = 120
        self.lock = threading.Lock()
        
        # Mode check
        self.active = CV2_AVAILABLE and MEDIAPIPE_AVAILABLE

    def start(self):
        """Starts background tracking thread if packages are available."""
        if not self.active:
            print("CV Gesture Control inactive: OpenCV or MediaPipe is not installed.")
            return False
            
        self.running = True
        self.thread = threading.Thread(target=self._tracking_loop, daemon=True)
        self.thread.start()
        return True

    def stop(self):
        """Stops background video capture thread."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=0.5)
        if self.cap:
            try:
                self.cap.release()
            except:
                pass
            self.cap = None

    def _tracking_loop(self):
        """Webcam processing loop running in background."""
        self.cap = cv2.VideoCapture(0)
        # Low resolution to maximize performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        
        mp_hands = mp.solutions.hands
        mp_draw = mp.solutions.drawing_utils
        
        # Initialize hands detector
        with mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        ) as hands:
            
            while self.running and self.cap.isOpened():
                ret, frame = self.cap.read()
                if not ret:
                    time.sleep(0.01)
                    continue
                    
                # Mirror frame (horizontal flip)
                frame = cv2.flip(frame, 1)
                h, w, c = frame.shape
                
                # Convert BGR to RGB for MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = hands.process(rgb_frame)
                
                # Reset actions
                local_left = False
                local_right = False
                local_fire = False
                
                if results.multi_hand_landmarks:
                    for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                        # Hand classification (Left vs. Right)
                        # Note: mp hand classification represents physical hand, mirrored on display
                        hand_info = results.multi_handedness[idx].classification[0]
                        label = hand_info.label  # "Left" or "Right"
                        
                        # Draw landmarks on CV frame
                        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                        
                        # Gather key coordinates
                        landmarks = hand_landmarks.landmark
                        # Wrist X position
                        wrist_x = landmarks[mp_hands.HandLandmark.WRIST].x
                        
                        # Control based on hand coordinates
                        # Hand on left half of camera feed -> steer left, right half -> steer right
                        if wrist_x < 0.4:
                            local_left = True
                        elif wrist_x > 0.6:
                            local_right = True
                            
                        # Detect Open Palm for shooting (check if tips of index, middle, ring, pinky are above their joints)
                        index_up = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP].y < landmarks[mp_hands.HandLandmark.INDEX_FINGER_PIP].y
                        middle_up = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_TIP].y < landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_PIP].y
                        ring_up = landmarks[mp_hands.HandLandmark.RING_FINGER_TIP].y < landmarks[mp_hands.HandLandmark.RING_FINGER_PIP].y
                        pinky_up = landmarks[mp_hands.HandLandmark.PINKY_FINGER_TIP].y < landmarks[mp_hands.HandLandmark.PINKY_FINGER_PIP].y
                        
                        if index_up and middle_up and ring_up and pinky_up:
                            local_fire = True

                # Apply controls safely
                self.move_left = local_left
                self.move_right = local_right
                self.fire = local_fire
                
                # Convert OpenCV frame to Pygame surface overlay
                small_frame = cv2.resize(frame, (self.frame_width, self.frame_height))
                rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                
                with self.lock:
                    self.webcam_frame = rgb_small
                    
                time.sleep(0.01)

    def get_webcam_surface(self):
        """Converts the active OpenCV frame buffer into a blittable Pygame Surface."""
        if not self.active or not self.running:
            return None
            
        with self.lock:
            if self.webcam_frame is None:
                return None
            
            # Create a Pygame surface from the raw RGB numpy data
            # Transpose array axes to match Pygame's pixel format
            frame_transposed = self.webcam_frame.swapaxes(0, 1)
            surface = pygame.surfarray.make_surface(frame_transposed)
            return surface
