from ultralytics import YOLO

class PerfumeDetector:
    def __init__(self, model_path="runs/detect/train4/weights/best.pt"):
        self.model = YOLO(model_path)
        print("✅ Modèle YOLO parfum chargé :", model_path)

    def detect(self, frame):
        results = self.model(frame, conf=0.5, classes=[0])
        detections = []

        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = self.model.names[cls_id]
                conf = float(box.conf[0])

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                detections.append({
                    "label": label,
                    "confidence": conf,
                    "bbox": (x1, y1, x2, y2)
                })

        return detections
