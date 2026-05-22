from .detection.detector import PerfumeDetector
from .classification.gender_cnn import predict_gender
from .ocr.ocr_reader import extract_text
from .matching.text_matcher import match_product
from ai_engine.recommender.hybrid_recommender import recommend_products

def run_ai_pipeline(image_path, products_db):
    detector = PerfumeDetector()
    detector.detect(image_path)

    text = extract_text(image_path)
    scores = match_product(text, products_db)

    if max(scores) > 0.75:
        return "FOUND"
    else:
        return recommend_products(...)
