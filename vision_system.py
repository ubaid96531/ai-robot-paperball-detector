"""
AI Robot Paperball Detector - Computer Vision System
Author: M.Sameer Saadi
Description: YOLO-based paperball detection with network communication
"""

from ultralytics import YOLO
import cv2
import socket
import threading

PI_IP = "YOUR_PI_IP_ADDRESS"  
SEND_PORT = 5005
RECV_PORT = 5006

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('', RECV_PORT))
sock.settimeout(0.01)

pi_reply = ""

print("Loading Trash Model ")
model = YOLO('best.pt') 

paper_class_id = None
for class_id, class_name in model.names.items():
    if class_name.lower() == "paperball":
        paper_class_id = class_id
        break

if paper_class_id is not None:
    print(f"Success: Found 'Paper' at Class ID {paper_class_id}. Ignoring all other trash.")
else:
    print("Warning: Couldn't find 'Paper' in the model's classes.")

DROIDCAM_URL = "http://YOUR_PHONE_IP:4747/video" 
cap = cv2.VideoCapture(DROIDCAM_URL)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

PERSIST_BASE = 20
PERSIST_MAX = 60
PERSIST_BOOST = 5
current_persist = PERSIST_BASE
last_box = None
frames_since_detection = 0

CONFIRM_FRAMES = 3
consecutive_detections = 0
box_confirmed = False
alert_sent = False

frame_count = 0
print("Starting Vision System... Hunting for crumpled paper.")

while True:
    cap.grab()
    ret, frame = cap.retrieve()
    if not ret:
        print("Failed to grab frame. Check DroidCam connection and IP.")
        break

    frame_count += 1

    if frame_count % 2 != 0:
        cv2.imshow("Rover Vision: Paper Hunter", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        continue
    if paper_class_id is not None:
        results = model.predict(frame, conf=0.45, classes=[paper_class_id], verbose=False)
    else:
        results = model.predict(frame, conf=0.45, verbose=False)

    detected_this_frame = False
    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            frame_area = frame.shape[0] * frame.shape[1]
            box_area = (x2 - x1) * (y2 - y1)
            if box_area > 0.4 * frame_area:
                continue

            detected_this_frame = True
            consecutive_detections += 1

            if consecutive_detections >= CONFIRM_FRAMES:
                box_confirmed = True
                last_box = (x1, y1, x2, y2)
                frames_since_detection = 0
                current_persist = min(current_persist + PERSIST_BOOST, PERSIST_MAX)

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)

                cv2.putText(frame, "Crumpled Paper!", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                if consecutive_detections >= CONFIRM_FRAMES and not alert_sent:
                    sock.sendto(b"PAPERBALL_DETECTED", (PI_IP, SEND_PORT))
                    print("[NET] Alert sent to Pi!")
                    alert_sent = True

    if not detected_this_frame:
        if consecutive_detections > 0:
            consecutive_detections = 0
            alert_sent = False


    try:
        data, _ = sock.recvfrom(1024)
        pi_reply = data.decode()
        print(f"[NET] Pi says: {pi_reply}")
    except socket.timeout:
        pass

    if not detected_this_frame and box_confirmed and last_box is not None and frames_since_detection < current_persist:
        frames_since_detection += 1
        x1, y1, x2, y2 = last_box
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 0), 2)
        cv2.putText(frame, "Crumpled Paper!", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 0), 2)

    if pi_reply:
        cv2.putText(frame, f"Pi: {pi_reply}", (10, frame.shape[0] - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

    cv2.imshow("Rover Vision: Paper Hunter", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
sock.close()
