from ultralytics import YOLO

class PerfumeDetector:
    def __init__(self, model_path):
        self.model = YOLO(model_path)

    def detect(self, frame):
        results = self.model(frame, conf=0.4)
        detections = []

        for r in results:
            for box in r.boxes:
                label = self.model.names[int(box.cls[0])]
                if label != "bottle":
                    continue

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                detections.append({
                    "label": "bottle",
                    "confidence": float(box.conf[0]),
                    "bbox": (x1, y1, x2, y2)
                })

        return detections
