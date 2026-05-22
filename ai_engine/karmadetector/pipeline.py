from ai_engine.karmadetector.detector import PerfumeDetector
from ai_engine.karmadetector.cropper import smart_crop
from ai_engine.karmadetector.ocr_engine import PerfumeOCR
from ai_engine.karmabot.engine import karmabot_from_ocr
from ai_engine.bottle_recongnition.matcher import match_bottle
from ai_engine.karmabot.engine import karmabot_from_bottle

class KarmaDetectorPipeline:
    def __init__(self, yolo_model_path):
        self.detector = PerfumeDetector(yolo_model_path)
        self.ocr = PerfumeOCR()

    def process_frame(self, frame):
        detections = self.detector.detect(frame)

        if not detections:
            return None

        det = detections[0]  # première bouteille
        crop = smart_crop(frame, det["bbox"])
        if crop is None:
            return None

        ocr_text = self.ocr.read_text(crop)

        # 🔗 LIAISON AVEC KARMA BOT
        result = karmabot_from_ocr(ocr_text)

        return {
            "ocr_text": ocr_text,
            "result": result
        }

    def detect_perfume_from_image(image_path):
        visual_match = match_bottle(image_path)[0]

        perfume_info = karmabot_from_bottle(
            visual_match["brand"],
            visual_match["perfume"]
        )

        return {
            "confidence": visual_match["score"],
            **perfume_info
        }
