import sys
import cv2
import torch
from pathlib import Path
from threading import Thread
import time

from audio.text_to_speech import speak
from audio.speech_to_text import listen
from brain.ai_brain import think
from vision.face_recognition import load_face_database, recognize_face

from hardware.eye_controller import send_eye_command  # ✅ already present

# ---------------- YOLO PATH ----------------
YOLO_PATH = Path.home() / "yolov9"
sys.path.append(str(YOLO_PATH))

# ---------------- DEVICE SAFE CHECK ----------------
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"🚀 Using device: {device}")

# ---------------- LOAD MODEL ----------------
model = torch.hub.load(
    "WongKinYiu/yolov9",
    "custom",
    str(YOLO_PATH / "yolov9-c.pt"),
    trust_repo=True
)

model.conf = 0.4
model.eval()
model.to(device)

if device == "cuda":
    torch.backends.cudnn.benchmark = True

# ---------------- LOAD FACE DATABASE ----------------
load_face_database()

# ---------------- STATES ----------------
person_present = False
conversation_running = False
current_person = None

last_seen_time = time.time()
LEAVE_TIMEOUT = 2.0  # seconds (prevents flicker)

# ---------------- FRAME SIZE (FOR SERVO MAP) ----------------
FRAME_W = 640
FRAME_H = 480


# ---------------- CONVERSATION THREAD ----------------
def conversation_loop(name):
    global conversation_running, person_present

    speak(f"Hello {name}. You can talk to me.")
    conversation_running = True

    while conversation_running:
        # ✅ DO NOT LISTEN IF PERSON LEFT
        if not person_present:
            time.sleep(0.5)
            continue

        text = listen()

        if text:
            reply = think(text)
            if "happy" in reply.lower():
                send_eye_command("happy")
            elif "sorry" in reply.lower():
                send_eye_command("sad")
            elif "wow" in reply.lower():
                send_eye_command("surprised")

            speak(reply)
            time.sleep(2.0)  # natural pause
        else:
            time.sleep(0.5)


# ---------------- VISION LOOP ----------------
def start_vision():
    global person_present, conversation_running, current_person, last_seen_time

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
    cap.set(cv2.CAP_PROP_FPS, 30)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    print("👁 Vision + Face Recognition + Servo Tracking Active")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        with torch.no_grad():
            results = model(frame)

        detections = results.pandas().xyxy[0]

        detected_person = False
        recognized_this_frame = None

        for _, row in detections.iterrows():
            if row["name"] == "person":
                detected_person = True
                last_seen_time = time.time()

                x1, y1, x2, y2 = map(int, [row.xmin, row.ymin, row.xmax, row.ymax])

                # -------- FACE ROI (upper body) --------
                face_y2 = y1 + int((y2 - y1) * 0.4)
                face_roi = frame[y1:face_y2, x1:x2]

                if face_roi.size != 0:
                    recognized_this_frame = recognize_face(face_roi)

                # -------- EYE TRACKING --------
                eye_x = x1 + (x2 - x1) // 2
                eye_y = y1 + int((face_y2 - y1) * 0.35)

                cv2.circle(frame, (eye_x, eye_y), 5, (0, 255, 0), -1)

                # ================= SERVO CONTROL (SAFE ADDITION) =================
                # -------- EYE COMMAND MAPPING --------
                if eye_x < FRAME_W * 0.4:
                    send_eye_command("lookleft")
                elif eye_x > FRAME_W * 0.6:
                    send_eye_command("lookright")
                else:
                    send_eye_command("center")

                if eye_y < FRAME_H * 0.4:
                    send_eye_command("lookup")
                elif eye_y > FRAME_H * 0.6:
                    send_eye_command("lookdown")


                # =================================================================

                if recognized_this_frame:
                    cv2.putText(
                        frame,
                        recognized_this_frame,
                        (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 0),
                        2
                    )

                break  # robot focuses on one person only

        # -------- PERSON ENTERED --------
        if detected_person and not person_present:
            person_present = True
            current_person = recognized_this_frame if recognized_this_frame else "there"

            if not conversation_running:
                Thread(
                    target=conversation_loop,
                    args=(current_person,),
                    daemon=True
                ).start()

        # -------- PERSON LEFT (WITH TIMEOUT) --------
        if person_present and (time.time() - last_seen_time > LEAVE_TIMEOUT):
            person_present = False
            conversation_running = False
            current_person = None
            speak("I cannot see you anymore.")

        cv2.imshow("Robot Head Vision (Face + Eyes)", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

