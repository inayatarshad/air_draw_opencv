✋ Air Drawing System (Computer Vision Project)

A real-time gesture-controlled drawing application built using OpenCV and MediaPipe.
Draw in the air using just your index finger — no mouse, no touch, no physical contact.

This project uses hand landmark detection to track finger positions and enables real-time digital drawing through webcam input.

🚀 Features

✍️ Draw using your index finger

🖐️ Two fingers = move cursor (no drawing)

✊ Fist gesture = clear canvas

🎨 Multiple color selection (gesture + keyboard)

🖌 Adjustable brush size

💾 Save your drawing as PNG

🧠 Real-time hand landmark tracking with MediaPipe

🪟 1280x720 HD canvas support

🧠 How It Works

The system uses:

MediaPipe Hands for 21-point hand landmark detection

Finger state detection (up/down logic using landmark positions)

Index fingertip tracking for drawing coordinates

A separate canvas layer merged with live webcam feed

Bitwise masking to overlay drawing on video

Finger logic:

Index finger up → Draw mode

Index + Middle up → Move mode

All fingers down (Fist) → Clear canvas

🛠 Technologies Used

Python

OpenCV

MediaPipe

NumPy
🎮 Controls
| Gesture           | Action            |
| ----------------- | ----------------- |
| Index finger up   | Draw              |
| Index + Middle up | Move (no drawing) |
| Fist              | Clear canvas      |

⌨ Keyboard Controls
| Key   | Action                         |
| ----- | ------------------------------ |
| Q     | Quit                           |
| S     | Save drawing                   |
| C     | Clear canvas                   |
| + / - | Increase / Decrease brush size |
| 1–5   | Change color                   |

🎨 Available Colors

Green

Purple

Cyan

White

Red

Color can be changed by:

Hovering index finger over color swatches

Pressing keys 1–5

WATCH THE DEMO HERE:
https://www.loom.com/share/16c785ed259d40f0b12b576c4148d394
