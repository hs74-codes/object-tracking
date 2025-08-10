import time
import numpy as np
import pandas as pd
from deep_sort_realtime.deepsort_tracker import DeepSort

class TrackerWrapper:
    def __init__(self, max_age=30, n_init=3, save_log=True, log_path="tracking_logs.csv"):
        self.tracker = DeepSort(max_age=max_age, n_init=n_init)
        self.save_log = save_log
        self.log_path = log_path
        self._log_rows = []

    def update(self, detections, frame):
        """
        detections: list of tuples (x1,y1,x2,y2,conf,cls,name)
        frame: frame image (for appearance features if used)
        returns: tracks list of dict: {track_id, ltrb, class_name, confidence}
        """
        ds_detections = []
        for det in detections:
            x1,y1,x2,y2,conf,cls,name = det
            w = x2 - x1
            h = y2 - y1
            # DeepSort expects [x,y,w,h] format and a confidence
            ds_detections.append(([x1, y1, w, h], conf, name))

        tracks = self.tracker.update_tracks(ds_detections, frame=frame)
        out_tracks = []
        ts = time.time()
        for t in tracks:
            if not t.is_confirmed():
                continue
            ltrb = t.to_ltrb()  # left, top, right, bottom
            track_id = t.track_id
            class_name = t.det_class if hasattr(t, "det_class") else "object"
            confidence = t.det_conf if hasattr(t, "det_conf") else None

            out = {
                "track_id": track_id,
                "ltrb": ltrb,
                "class_name": class_name,
                "confidence": confidence
            }
            out_tracks.append(out)

            if self.save_log:
                self._log_rows.append({
                    "timestamp": ts,
                    "track_id": track_id,
                    "class_name": class_name,
                    "confidence": confidence,
                    "left": ltrb[0],
                    "top": ltrb[1],
                    "right": ltrb[2],
                    "bottom": ltrb[3]
                })
        return out_tracks

    def save_logs(self):
        if not self.save_log:
            return
        if len(self._log_rows) == 0:
            return
        df = pd.DataFrame(self._log_rows)
        existing = None
        try:
            existing = pd.read_csv(self.log_path)
            df = pd.concat([existing, df], ignore_index=True)
        except Exception:
            pass
        df.to_csv(self.log_path, index=False)
        self._log_rows = []
