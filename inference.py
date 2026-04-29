from ultralytics import YOLO
import config

class StoreModel:
    def __init__(self):
        # Initialize YOLO model
        # Using Ultralytics YOLOv8 which has built-in tracking
        self.model = YOLO(config.MODEL_PATH)
        
    def track(self, frame):
        # We run tracking to persist IDs across frames
        # persist=True enables tracking, tracker="bytetrack.yaml" uses ByteTrack natively in ultralytics
        # imgsz=416 resizes frame before inference for speed on Jetson Nano
        results = self.model.track(frame, persist=True, tracker="bytetrack.yaml", verbose=False, imgsz=416)
        return results
