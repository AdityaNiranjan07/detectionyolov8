import cv2
import time
import csv
from datetime import datetime
import matplotlib.pyplot as plt
from ultralytics import YOLO
from tracker import BirdTracker
from utils import draw_box, draw_info, draw_alert

# ── CONFIG ──────────────────────────────────────────────
MODEL_PATH  = "yolov8n.pt"
VIDEO_PATH  = "test.mp4"
OUTPUT_PATH = "output.mp4"
CSV_PATH    = "detections.csv"
CONF        = 0.3
ALERT_COUNT = 10
USE_WEBCAM  = False
# ────────────────────────────────────────────────────────

def main():
    model = YOLO(MODEL_PATH)
    class_names = model.names

    target_class_ids = {cid: cname for cid, cname in class_names.items()}
    print(f"Detecting all {len(target_class_ids)} classes!")

    cap = cv2.VideoCapture(0 if USE_WEBCAM else VIDEO_PATH)
    if not cap.isOpened():
        print(f"ERROR: Cannot open video '{VIDEO_PATH}'")
        return

    fps_video = cap.get(cv2.CAP_PROP_FPS)
    writer = cv2.VideoWriter(OUTPUT_PATH,
                             cv2.VideoWriter_fourcc(*"mp4v"),
                             fps_video, (1280, 720))

    tracker = BirdTracker(max_disappeared=25, max_distance=90)
    prev_time = time.time()
    bird_count_history = []
    frame_count = 0

    csv_file = open(CSV_PATH, "w", newline="")
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(["timestamp", "frame", "object", "id", "x1", "y1", "x2", "y2"])

    print("Running... Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.resize(frame, (1280, 720))
        frame_count += 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        results = model(frame, conf=CONF, verbose=False)[0]

        centroids = []
        boxes_map = {}

        for box in results.boxes:
            cls_id = int(box.cls[0])
            if cls_id not in target_class_ids:
                continue
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            centroids.append((cx, cy))
            boxes_map[(cx, cy)] = (x1, y1, x2, y2, target_class_ids[cls_id])

        tracked_objects = tracker.update(centroids)

        for obj_id, (cx, cy) in tracked_objects.items():
            key = min(boxes_map.keys(),
                      key=lambda k: abs(k[0]-cx) + abs(k[1]-cy),
                      default=None)
            if key and abs(key[0]-cx) + abs(key[1]-cy) < 60:
                x1, y1, x2, y2, cls_name = boxes_map[key]
                draw_box(frame, obj_id, x1, y1, x2, y2, cls_name.capitalize())
                csv_writer.writerow([timestamp, frame_count, cls_name, obj_id, x1, y1, x2, y2])

        curr_time = time.time()
        fps = 1.0 / (curr_time - prev_time + 1e-6)
        prev_time = curr_time

        draw_info(frame, len(tracked_objects), fps, "Objects")
        bird_count_history.append(len(tracked_objects))
        draw_alert(frame, len(tracked_objects), ALERT_COUNT)
        if len(tracked_objects) > ALERT_COUNT:
            print(f"!! ALERT !! {len(tracked_objects)} objects on screen!")

        writer.write(frame)
        cv2.imshow("Detection & Tracking", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    writer.release()
    csv_file.close()
    cv2.destroyAllWindows()
    print(f"Done! Output saved to '{OUTPUT_PATH}'")

    plt.figure(figsize=(12, 5))
    plt.plot(bird_count_history, color='royalblue', linewidth=2)
    plt.title("Object Count Over Time")
    plt.xlabel("Frame")
    plt.ylabel("Number of Objects")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("object_count_graph.png")
    plt.show()
    print("Graph saved as 'object_count_graph.png'")

if __name__ == "__main__":
    main()