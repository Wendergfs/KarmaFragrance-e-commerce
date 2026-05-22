import cv2
import numpy as np

# 🔹 YOLO detector
from ai_engine.detection.detector import PerfumeDetector

# 🔹 OCR
from ai_engine.ocr.ocr_engine import PerfumeOCR

# 🔹 Bottle recognition (CLIP)
from ai_engine.bottle_recongnition.matcher import match_bottle

# 🔹 KarmaBot (dataset intelligence)
from ai_engine.karmabot.engine import karmabot_from_bottle
from ultralytics import YOLO
import torch

device = 0 if torch.cuda.is_available() else "cpu"

# =========================
# INITIALISATION (UNE FOIS)
# =========================

detector = PerfumeDetector(
    model_path="runs/detect/train4/weights/best.pt"
)
# Exemple d’inférence GPU







# =========================
# UTILS
# =========================

def crop_from_bbox(frame, bbox):
    """Crop sécurisé"""
    x1, y1, x2, y2 = bbox
    h, w, _ = frame.shape

    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(w, x2)
    y2 = min(h, y2)

    crop = frame[y1:y2, x1:x2]

    if crop.size == 0:
        return None

    return crop


# =========================
# CORE PIPELINE
# =========================

def karmadetector_from_image(image_path):
    """
    Pipeline COMPLET :
    image -> YOLO -> crop -> CLIP + OCR -> KarmaBot
    """

    # 1️⃣ Charger image
    frame = cv2.imread(image_path)
    if frame is None:
        return {"status": "error", "message": "Image non lisible"}

    # 2️⃣ Détection bouteille
    detections = detector.detect(frame)

    if not detections:
        return {"status": "no_bottle_detected"}

    # On prend la meilleure détection
    det = detections[0]
    bbox = det["bbox"]

    crop = crop_from_bbox(frame, bbox)
    if crop is None:
        return {"status": "invalid_crop"}

    # 3️⃣ Reconnaissance bouteille (CLIP)
    try:
        clip_result = match_bottle(crop)[0]
    except Exception as e:
        return {
            "status": "clip_error",
            "error": str(e)
        }

    # Exemple clip_result :
    # {
    #   "brand": "dior",
    #   "perfume": "sauvage",
    #   "score": 0.72
    # }

    # 4️⃣ OCR
    ocr = PerfumeOCR()
    ocr_text = ocr.read_text(
        cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    )

    # 5️⃣ Fusion logique (simple et efficace)
    brand = clip_result["brand"]
    perfume = clip_result["perfume"]
    confidence = float(clip_result["score"])

    # Sécurité OCR (optionnelle mais utile)
    if confidence < 0.60 and ocr_text:
        ocr_upper = ocr_text.upper()
        if brand.upper() not in ocr_upper:
            # CLIP douteux → on garde quand même mais on baisse la confiance
            confidence *= 0.85

    # 6️⃣ KarmaBot → infos parfum
    try:
        perfume_details = karmabot_from_bottle(brand, perfume)
    except Exception as e:
        return {
            "status": "perfume_not_found",
            "brand": brand,
            "perfume": perfume,
            "error": str(e)
        }

    # 7️⃣ Résultat final
    return {
        "status": "success",
        "ocr_text": ocr_text,
        "confidence": round(confidence, 3),
        "detected_perfume": {
            "brand": brand,
            "name": perfume
        },
        "details": perfume_details
    }
