# AI Gesture & Voice Control System

A contactless computer control system that uses **Computer Vision** and **Voice Recognition** to control system volume, screen brightness, and lock the workstation. This project leverages MediaPipe for hand tracking and Google Speech Recognition for voice commands.

## 🌟 Features

* **Right Hand (Volume Control):**
    * **Pinch (Index + Thumb):** Lowers Volume.
    * **Open Hand (Index + Thumb far apart):** Increases Volume.
* **Left Hand (Brightness Control):**
    * **Close Fist:** Lowers Brightness (0%).
    * **Open Palm:** Increases Brightness (100%).
* **Voice Command (Security):**
    * Say **"Close"** to instantly lock your Windows workstation.
    * Runs on a background thread to ensure video feed remains smooth.

## 🛠️ Tech Stack

* **Python 3.x**
* **OpenCV:** For video capture and image processing.
* **MediaPipe:** For real-time hand landmark detection.
* **PyAutoGUI:** For simulating keyboard volume presses.
* **Screen Brightness Control:** For adjusting monitor brightness.
* **Speech Recognition:** For detecting voice commands.

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/SunX97/ai-gesture-control.git](https://github.com/SunX97/ai-gesture-control.git)
    cd ai-gesture-control
    ```

2.  **Install required dependencies:**
    ```bash
    pip install opencv-python mediapipe pyautogui numpy screen-brightness-control SpeechRecognition pyaudio
    ```
    *Note: If you are on Windows and `pyaudio` fails to install, try installing it via `pipwin`:*
    ```bash
    pip install pipwin
    pipwin install pyaudio
    ```

## 🚀 How to Run

1.  Navigate to the `python` folder (if that's where you moved the file):
    ```bash
    cd python
    ```
2.  Run the script:
    ```bash
    python volume_control.py
    ```

## 🎮 Controls Guide

| Action | Gesture / Trigger | Description |
| :--- | :--- | :--- |
| **Volume Down** | Right Hand Pinch 🤏 | Bring Index finger and Thumb close together. |
| **Volume Up** | Right Hand Spread 🖐️ | Move Index finger and Thumb apart. |
| **Brightness** | Left Hand Open/Close ✊/✋ | Clenching fist dims screen; opening hand brightens it. |
| **Lock Screen** | Voice Command 🎙️ | Clearly say the word **"CLOSE"**. |

## ⚠️ Troubleshooting

* **Voice not working?** Ensure your microphone is set as the default input device in Windows settings.
* **Hand not detected?** Ensure your room is well-lit and your hand is within the camera frame.
* **Brightness error?** Some external monitors do not support software brightness control (DDC/CI). This works best on laptops.

## 📝 License

This project is open-source and available for educational purposes.
