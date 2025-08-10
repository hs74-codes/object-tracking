from flask import Flask, render_template, Response, request, url_for
import cv2
from model_utils import load_model
from detection import run_detection
from tracking import TrackerWrapper
import argparse
import threading

app = Flask(__name__)

# Globals (simple approach)
USE_GPU = False
MODEL_PATH = "models/yolov8n.pt"
CONF_THRESH = 0.35
VIDEO_SRC = 0  # webcam

# Load model and tracker
model = load_model(MODEL_PATH, use_gpu=USE_GPU)
tracker = TrackerWrapper(save_log=True, log_path="tracking_logs.csv")

cap = cv2.VideoCapture(VIDEO_SRC)
lock = threading.Lock()

def gen_frames():
    """Yield frames as multipart for Flask streaming."""
    while True:
        with lock:
            success, frame = cap.read()
            if not success:
                break

        # Run detection
        dets = run_detection(model, frame, conf_thresh=CONF_THRESH)

        # Update tracker
        tracks = tracker.update(dets, frame)

        # Draw boxes and labels
        for det in dets:
            x1,y1,x2,y2,conf,cls,name = det
            cv2.rectangle(frame, (x1,y1), (x2,y2), (20,20,20), 2)  # base border

        for t in tracks:
            l,tops,r,b = map(int, t["ltrb"])
            track_id = t["track_id"]
            cname = t["class_name"]
            # Choose color by track_id deterministically
            color = ((track_id * 37) % 255, (track_id * 91) % 255, (track_id * 53) % 255)
            cv2.rectangle(frame, (l, tops), (r, b), color, 2)
            label = f"{cname} ID:{track_id}"
            cv2.putText(frame, label, (l, tops-10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 2)

        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/stop')
def stop_camera():
    with lock:
        cap.release()
    tracker.save_logs()
    return "Stopped"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--gpu", action="store_true", help="Use GPU")
    parser.add_argument("--src", type=int, default=0, help="Video source index")
    args = parser.parse_args()
    USE_GPU = args.gpu
    VIDEO_SRC = args.src
    cap = cv2.VideoCapture(VIDEO_SRC)
    model = load_model(MODEL_PATH, use_gpu=USE_GPU)
    app.run(host='0.0.0.0', port=5000, debug=True)
