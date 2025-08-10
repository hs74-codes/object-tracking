from ultralytics import YOLO
import os

def load_model(model_path='models/yolov8n.pt', use_gpu=False):
    device = 0 if use_gpu else 'cpu'
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found at {model_path}. Run download_model.sh or place model file there.")
    model = YOLO(model_path)
    try:
        model.to(device)
    except Exception:
        # ultralytics may auto-handle device
        pass
    return model
