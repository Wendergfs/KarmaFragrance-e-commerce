from ai_engine.detection.detector import PerfumeDetector
from ai_engine.ocr.ocr_engine import PerfumeOCR
from ai_engine.bottle_recongnition.matcher import match_bottle
from ai_engine.karmabot.engine import karmabot_from_ocr

import cv2

detector = PerfumeDetector("runs/detect/train4/weights/best.pt")
ocr = PerfumeOCR()

def run_karmadetector(image_path):
    image = cv2.imread(image_path)
    detections = detector.detect(image)

    if not detections:
        return {"status": "no_bottle"}

    # 1️⃣ prendre la meilleure détection
    det = max(detections, key=lambda d: d["confidence"])
    x1, y1, x2, y2 = det["bbox"]
    crop = image[y1:y2, x1:x2]

    # 2️⃣ reconnaissance visuelle CLIP
    bottle_match = match_bottle(crop)

    # 3️⃣ OCR backup
    ocr_text = ocr.read_text(crop)

    # 4️⃣ décision intelligente
    if bottle_match["score"] > 0.65:
        final_query = bottle_match["name"]
    else:
        final_query = ocr_text

    # 5️⃣ appel KarmaBot
    result = karmabot_from_ocr(final_query)

    return {
        "detected_by": "image" if bottle_match["score"] > 0.65 else "ocr",
        "bottle_match": bottle_match,
        "ocr_text": ocr_text,
        "karmabot": result
    }
