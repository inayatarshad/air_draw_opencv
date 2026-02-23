import cv2
import mediapipe as mp
import numpy as np

# ── Setup ──────────────────────────────────────────────────────────────────────
mp_hands = mp.solutions.hands
mp_draw  = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Canvas to draw on
canvas = np.zeros((720, 1280, 3), dtype=np.uint8)

# Colors to choose from (BGR)
COLORS = {
    "green":  (0, 255, 140),
    "purple": (255, 0, 200),
    "cyan":   (255, 255, 0),
    "white":  (255, 255, 255),
    "red":    (0, 0, 255),
}
color_names  = list(COLORS.keys())
color_values = list(COLORS.values())
current_color_idx = 0

brush_size   = 5
prev_x, prev_y = None, None


# ── Helper Functions ───────────────────────────────────────────────────────────

def get_landmark_pos(landmarks, idx, w, h):
    lm = landmarks[idx]
    return int(lm.x * w), int(lm.y * h)

def count_fingers_up(landmarks, w, h):
    """Returns list of which fingers are up [thumb, index, middle, ring, pinky]"""
    fingers = []

    # Thumb (compare x for left/right hand simplification)
    thumb_tip  = get_landmark_pos(landmarks, 4, w, h)
    thumb_ip   = get_landmark_pos(landmarks, 3, w, h)
    fingers.append(1 if thumb_tip[0] < thumb_ip[0] else 0)

    # 4 fingers — tip above pip joint means finger is up
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    for tip, pip in zip(tips, pips):
        tip_y = get_landmark_pos(landmarks, tip, w, h)[1]
        pip_y = get_landmark_pos(landmarks, pip, w, h)[1]
        fingers.append(1 if tip_y < pip_y else 0)

    return fingers  # [thumb, index, middle, ring, pinky]

def draw_ui(frame, color, brush, mode):
    h, w = frame.shape[:2]

    # Color swatches at top
    for i, (name, col) in enumerate(COLORS.items()):
        x = 30 + i * 70
        cv2.circle(frame, (x, 40), 20, col, -1)
        if i == current_color_idx:
            cv2.circle(frame, (x, 40), 23, (255, 255, 255), 2)

    # Brush size indicator
    cv2.putText(frame, f"BRUSH: {brush}", (w - 160, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 1)

    # Mode indicator
    mode_color = (0, 255, 140) if mode == "DRAW" else (0, 100, 255)
    cv2.putText(frame, f"MODE: {mode}", (w - 160, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, mode_color, 1)

    # Instructions bottom
    instructions = "[Q] Quit  [S] Save  [C] Clear  [+/-] Brush  [1-5] Color"
    cv2.putText(frame, instructions, (20, h - 15),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (80, 80, 80), 1)


# ── Main Loop ─────────────────────────────────────────────────────────────────
print("✋ Air Drawing System Started")
print("   Index finger up = Draw")
print("   Two fingers up  = Move (no draw)")
print("   Fist            = Clear canvas")
print("   Press Q to quit, S to save\n")

cv2.namedWindow("✋ Air Drawing System", cv2.WINDOW_NORMAL)
cv2.resizeWindow("✋ Air Drawing System", 1280, 720)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)  # Mirror
    h, w  = frame.shape[:2]
    rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb)

    mode     = "IDLE"
    draw_color = color_values[current_color_idx]

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]
        lms = hand_landmarks.landmark

        # Draw hand skeleton
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
            mp_draw.DrawingSpec(color=(40, 40, 40), thickness=1, circle_radius=2),
            mp_draw.DrawingSpec(color=(60, 60, 60), thickness=1))

        fingers = count_fingers_up(lms, w, h)
        index_x, index_y = get_landmark_pos(lms, 8, w, h)

        # Fist = clear
        if sum(fingers) == 0:
            canvas = np.zeros((h, w, 3), dtype=np.uint8)
            prev_x, prev_y = None, None
            mode = "CLEAR"

        # One finger (index only) = draw
        elif fingers[1] == 1 and fingers[2] == 0:
            mode = "DRAW"

            # Check if hovering over color swatches
            for i in range(len(COLORS)):
                sx = 30 + i * 70
                if abs(index_x - sx) < 22 and abs(index_y - 40) < 22:
                    current_color_idx = i
                    prev_x, prev_y = None, None

            if prev_x is not None and prev_y is not None:
                cv2.line(canvas, (prev_x, prev_y), (index_x, index_y),
                         draw_color, brush_size)

            prev_x, prev_y = index_x, index_y

            # Draw cursor dot
            cv2.circle(frame, (index_x, index_y), brush_size, draw_color, -1)

        # Two fingers = move without drawing
        elif fingers[1] == 1 and fingers[2] == 1:
            mode = "MOVE"
            prev_x, prev_y = None, None
            cv2.circle(frame, (index_x, index_y), brush_size, (100, 100, 100), 2)

        else:
            prev_x, prev_y = None, None

    else:
        prev_x, prev_y = None, None

    # Merge canvas onto frame
    canvas_gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(canvas_gray, 10, 255, cv2.THRESH_BINARY)
    mask_inv = cv2.bitwise_not(mask)
    frame_bg = cv2.bitwise_and(frame, frame, mask=mask_inv)
    combined = cv2.add(frame_bg, canvas)

    # UI overlay
    draw_ui(combined, draw_color, brush_size, mode)

    cv2.imshow("✋ Air Drawing System", combined)
    cv2.waitKey(1)
    # Key controls
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('s'):
        filename = "drawing.png"
        cv2.imwrite(filename, canvas)
        print(f"💾 Saved as {filename}")
    elif key == ord('c'):
        canvas = np.zeros((h, w, 3), dtype=np.uint8)
        print("🗑 Canvas cleared")
    elif key == ord('+') or key == ord('='):
        brush_size = min(brush_size + 2, 40)
    elif key == ord('-'):
        brush_size = max(brush_size - 2, 2)
    elif key == ord('1'): current_color_idx = 0
    elif key == ord('2'): current_color_idx = 1
    elif key == ord('3'): current_color_idx = 2
    elif key == ord('4'): current_color_idx = 3
    elif key == ord('5'): current_color_idx = 4

cap.release()
cv2.destroyAllWindows()
print("👋 Bye!")