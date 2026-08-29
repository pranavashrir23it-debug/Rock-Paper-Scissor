import os
import cv2
import math
import numpy as np

# Official MediaPipe Tasks 1.0+ Engine
import mediapipe as mp
from mediapipe.tasks.python import vision, core

ASSET_PATH = os.path.join(os.path.dirname(__file__), "assets", "hand_landmarker.task")

class GestureDetector:
    def __init__(self):
        self.history_length = 3
        self.gesture_history = []
        self.last_gesture = "NONE"
        self.finger_states = {"thumb": False, "index": False, "middle": False, "ring": False, "pinky": False}
        self.landmarker = None
        self.mp_enabled = False

        if os.path.exists(ASSET_PATH):
            try:
                base_opts = core.base_options.BaseOptions(model_asset_path=ASSET_PATH)
                opts = vision.HandLandmarkerOptions(
                    base_options=base_opts,
                    running_mode=vision.RunningMode.IMAGE,
                    num_hands=1,
                    min_hand_detection_confidence=0.4,
                    min_tracking_confidence=0.4
                )
                self.landmarker = vision.HandLandmarker.create_from_options(opts)
                self.mp_enabled = True
                print("[GestureDetector] Official MediaPipe HandLandmarker 1.0 initialized successfully!")
            except Exception as e:
                print(f"[GestureDetector] MediaPipe Init Note: {e}")

    def dist(self, p1, p2):
        return math.hypot(p1.x - p2.x, p1.y - p2.y)

    def detect_gesture(self, image_rgb):
        """
        Detects hand posture using Official MediaPipe HandLandmarker 1.0:
        - ✊ ROCK: All 5 fingers folded into fist.
        - ✌️ SCISSORS: Only Index & Middle fingers extended, Ring & Pinky folded.
        - ✋ PAPER: All 5 fingers extended open.
        """
        raw_gesture = "NONE"
        hand_landmarks_out = None

        if self.mp_enabled and self.landmarker:
            try:
                # Convert RGB numpy array to MediaPipe Image
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
                result = self.landmarker.detect(mp_image)

                if result and result.hand_landmarks and len(result.hand_landmarks) > 0:
                    hand_landmarks = result.hand_landmarks[0]  # List of 21 Landmark points
                    hand_landmarks_out = hand_landmarks
                    wrist = hand_landmarks[0]

                    # Wrist distance check: Extended finger tips are further from wrist than PIP joints
                    index_open = self.dist(hand_landmarks[8], wrist) > self.dist(hand_landmarks[6], wrist)
                    middle_open = self.dist(hand_landmarks[12], wrist) > self.dist(hand_landmarks[10], wrist)
                    ring_open = self.dist(hand_landmarks[16], wrist) > self.dist(hand_landmarks[14], wrist)
                    pinky_open = self.dist(hand_landmarks[20], wrist) > self.dist(hand_landmarks[18], wrist)
                    thumb_open = self.dist(hand_landmarks[4], hand_landmarks[17]) > self.dist(hand_landmarks[3], hand_landmarks[17])

                    self.finger_states = {
                        "thumb": thumb_open,
                        "index": index_open,
                        "middle": middle_open,
                        "ring": ring_open,
                        "pinky": pinky_open
                    }

                    # Exact Posture Rules:
                    # ✌️ SCISSORS: Index & Middle open, Ring & Pinky closed
                    if index_open and middle_open and (not ring_open) and (not pinky_open):
                        raw_gesture = "SCISSORS"
                    # ✋ PAPER: All 4 main fingers open
                    elif index_open and middle_open and ring_open and pinky_open:
                        raw_gesture = "PAPER"
                    # ✊ ROCK: All 4 main fingers closed into fist
                    elif (not index_open) and (not middle_open) and (not ring_open) and (not pinky_open):
                        raw_gesture = "ROCK"
                    else:
                        open_count = sum([index_open, middle_open, ring_open, pinky_open])
                        if open_count >= 3:
                            raw_gesture = "PAPER"
                        elif open_count == 2 and index_open and middle_open:
                            raw_gesture = "SCISSORS"
                        elif open_count <= 1:
                            raw_gesture = "ROCK"
            except Exception as e:
                pass

        if raw_gesture == "NONE":
            raw_gesture = self.opencv_contour_gesture(image_rgb)

        self.gesture_history.append(raw_gesture)
        if len(self.gesture_history) > self.history_length:
            self.gesture_history.pop(0)

        counts = {}
        for g in self.gesture_history:
            counts[g] = counts.get(g, 0) + 1
        gesture = max(counts, key=counts.get)
        self.last_gesture = gesture

        return gesture, hand_landmarks_out

    def opencv_contour_gesture(self, image_rgb):
        """
        Pure OpenCV hand gesture detection using YCrCb skin thresholding
        and convexity defects as a backup.
        """
        try:
            bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
            ycrcb = cv2.cvtColor(bgr, cv2.COLOR_BGR2YCrCb)
            
            min_YCrCb = np.array([0, 133, 77], np.uint8)
            max_YCrCb = np.array([255, 173, 127], np.uint8)
            
            skin_mask = cv2.inRange(ycrcb, min_YCrCb, max_YCrCb)
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            skin_mask = cv2.erode(skin_mask, kernel, iterations=1)
            skin_mask = cv2.dilate(skin_mask, kernel, iterations=2)
            skin_mask = cv2.GaussianBlur(skin_mask, (5, 5), 0)

            contours, _ = cv2.findContours(skin_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contours:
                return "NONE"

            max_cnt = max(contours, key=cv2.contourArea)
            if cv2.contourArea(max_cnt) < 6000:
                return "NONE"

            hull = cv2.convexHull(max_cnt, returnPoints=False)
            if len(hull) < 3:
                return "NONE"

            defects = cv2.convexityDefects(max_cnt, hull)
            if defects is None:
                return "ROCK"

            finger_gaps = 0
            for i in range(defects.shape[0]):
                s, e, f, d = defects[i, 0]
                start = tuple(max_cnt[s][0])
                end = tuple(max_cnt[e][0])
                far = tuple(max_cnt[f][0])

                a = math.hypot(end[0] - start[0], end[1] - start[1])
                b = math.hypot(far[0] - start[0], far[1] - start[1])
                c = math.hypot(end[0] - far[0], end[1] - far[1])

                if b * c != 0:
                    angle = math.acos((b**2 + c**2 - a**2) / (2 * b * c))
                    depth = d / 256.0
                    if angle <= math.pi / 2.1 and depth > 15:
                        finger_gaps += 1

            if finger_gaps == 0:
                return "ROCK"
            elif finger_gaps == 1:
                return "SCISSORS"
            elif finger_gaps >= 2:
                return "PAPER"
            else:
                return "NONE"
        except Exception:
            return "NONE"

    def draw_styled_landmarks(self, frame, hand_landmarks):
        """Renders neon joint landmarks overlay on video frame."""
        if not hand_landmarks:
            return frame
        try:
            h, w, c = frame.shape
            points = []
            for lm in hand_landmarks:
                cx, cy = int(lm.x * w), int(lm.y * h)
                points.append((cx, cy))

            connections = [
                (0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
                (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),
                (13,17),(17,18),(18,19),(19,20),(0,17)
            ]
            for p1, p2 in connections:
                cv2.line(frame, points[p1], points[p2], (255, 0, 200), 2, cv2.LINE_AA)
            for idx, (cx, cy) in enumerate(points):
                if idx in [4, 8, 12, 16, 20]:
                    cv2.circle(frame, (cx, cy), 8, (0, 255, 255), -1, cv2.LINE_AA)
                else:
                    cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1, cv2.LINE_AA)
        except Exception:
            pass
        return frame
