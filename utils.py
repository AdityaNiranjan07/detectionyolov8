import cv2
import random

def get_color(obj_id):
    random.seed(obj_id * 42)
    return (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))

def draw_box(frame, obj_id, x1, y1, x2, y2, label_name="Object"):
    color = get_color(obj_id)
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
    label = f"{label_name} {obj_id}"
    (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
    cv2.rectangle(frame, (x1, y1 - th - 6), (x1 + tw + 4, y1), color, -1)
    cv2.putText(frame, label, (x1 + 2, y1 - 4),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)

def draw_info(frame, count, fps, label_name="Objects"):
    cv2.putText(frame, f"{label_name}: {count}", (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 255, 255), 2)
    cv2.putText(frame, f"FPS: {fps:.1f}", (frame.shape[1] - 130, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 100), 2)

def draw_alert(frame, count, threshold):
    if count > threshold:
        cv2.putText(frame, f"!! ALERT: {count} OBJECTS DETECTED !!",
                    (frame.shape[1]//2 - 300, frame.shape[0] - 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)
        cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]),
                      (0, 0, 255), 4)