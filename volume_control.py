import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import cv2
import mediapipe as mp
import pyautogui
import time
import math
import numpy as np
import screen_brightness_control as sbc
import ctypes # Used to lock Windows
import speech_recognition as sr
import threading # Crucial for running audio without freezing video

# --- CONFIGURATION ---
VOLUME_COOLDOWN = 0.05
last_action_time = 0

# Hand Thresholds
PINCH_THRESHOLD = 0.06     # Right Hand Volume
RELEASE_THRESHOLD = 0.15
MIN_CLOSED_DIST = 0.03     # Left Hand Brightness
MAX_OPEN_DIST = 0.22

# Global flag to trigger lock from the audio thread
lock_triggered = False

# --- AUDIO LISTENING THREAD ---
def listen_for_commands():
    global lock_triggered
    recognizer = sr.Recognizer()
    
    # Adjust sensitivity
    recognizer.energy_threshold = 4000 
    
    with sr.Microphone() as source:
        # Calibrate for a second to handle background noise
        recognizer.adjust_for_ambient_noise(source, duration=1)
        
        while True:
            try:
                # 'phrase_time_limit' ensures it doesn't listen forever if background is noisy
                print("Listening for 'Close'...")
                audio = recognizer.listen(source, timeout=None, phrase_time_limit=3)
                
                # Convert speech to text
                command = recognizer.recognize_google(audio).lower()
                print(f"Heard: {command}")
                
                if "close" in command:
                    print("Lock command recognized!")
                    lock_triggered = True
                    # Optional: Sleep briefly to prevent double triggering
                    time.sleep(2)
                    
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass # Speech was unintelligible
            except sr.RequestError:
                print("Network error with Speech API")
            except Exception as e:
                print(f"Audio Error: {e}")

# --- START AUDIO THREAD ---
# Daemon=True means this thread dies when the main program closes
audio_thread = threading.Thread(target=listen_for_commands, daemon=True)
audio_thread.start()

# --- MEDIAPIPE SETUP ---
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

print("System Started.")
print("RIGHT HAND: Pinch for Volume.")
print("LEFT HAND:  Open/Close for Brightness.")
print("VOICE:      Say 'CLOSE' to Lock Screen.")

while cap.isOpened():
    # 1. Check if lock was triggered by audio thread
    if lock_triggered:
        # Lock Windows
        ctypes.windll.user32.LockWorkStation()
        lock_triggered = False 
        time.sleep(1) 

    # 2. Process Video
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    # UI Background
    cv2.rectangle(frame, (10, 10), (600, 110), (0, 0, 0), -1)
    
    # Status Message
    cv2.putText(frame, "Voice: Say 'CLOSE' to Lock", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)

    if results.multi_hand_landmarks:
        for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            
            label = handedness.classification[0].label 
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            thumb_tip = hand_landmarks.landmark[4]
            index_tip = hand_landmarks.landmark[8]

            # --- RIGHT HAND (Volume) ---
            if label == 'Right':
                distance = math.hypot(index_tip.x - thumb_tip.x, index_tip.y - thumb_tip.y)
                
                # Visuals
                cx1, cy1 = int(thumb_tip.x * w), int(thumb_tip.y * h)
                cx2, cy2 = int(index_tip.x * w), int(index_tip.y * h)
                cv2.line(frame, (cx1, cy1), (cx2, cy2), (255, 0, 255), 3)

                vol_status = "Vol: Hold"
                vol_color = (200, 200, 200)

                if distance < PINCH_THRESHOLD:
                    vol_status = "Vol: DOWN"
                    vol_color = (0, 0, 255)
                    if time.time() - last_action_time > VOLUME_COOLDOWN:
                        pyautogui.press('volumedown')
                        last_action_time = time.time()
                elif distance > RELEASE_THRESHOLD:
                    vol_status = "Vol: UP"
                    vol_color = (0, 255, 0)
                    if time.time() - last_action_time > VOLUME_COOLDOWN:
                        pyautogui.press('volumeup')
                        last_action_time = time.time()

                cv2.putText(frame, vol_status, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, vol_color, 2)

            # --- LEFT HAND (Brightness) ---
            if label == 'Left':
                fingers = [8, 12, 16, 20]
                total_dist = 0
                for tip_id in fingers:
                    tip = hand_landmarks.landmark[tip_id]
                    d = math.hypot(tip.x - thumb_tip.x, tip.y - thumb_tip.y)
                    total_dist += d
                
                avg_dist = total_dist / 4
                brightness_level = np.interp(avg_dist, [MIN_CLOSED_DIST, MAX_OPEN_DIST], [0, 100])
                
                try:
                    sbc.set_brightness(int(brightness_level))
                except:
                    pass

                cv2.putText(frame, f"Bright: {int(brightness_level)}%", (300, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

    cv2.imshow('AI Control Center', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()