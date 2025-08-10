import cv2
import numpy as np

def run_detection(model, frame, conf_thresh=0.35):
    """
    Run YOLO model on frame and return list of detections:
      detections = [ (x1,y1,x2,y2, confidence, class_id, class_name) , ... ]
    """
    results = model(frame)[0]   # ultralytics returns a Results object; [0] picks first
    detections = []
    if results.boxes is None:
        return detections

    for box in results.boxes:
        conf = float(box.conf.cpu().numpy()) if hasattr(box.conf, "cpu") else float(box.conf)
        if conf < conf_thresh:
            continue
        xyxy = box.xyxy[0].cpu().numpy() if hasattr(box.xyxy, "cpu") else box.xyxy[0]
        x1, y1, x2, y2 = map(int, xyxy.tolist())
        cls = int(box.cls.cpu().numpy()) if hasattr(box.cls, "cpu") else int(box.cls)
        name = model.names[cls] if hasattr(model, "names") else str(cls)
        detections.append((x1, y1, x2, y2, conf, cls, name))
    return detections
