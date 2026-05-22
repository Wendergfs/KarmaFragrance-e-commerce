from ai_engine.ocr.ocr_reader import read_text
from ai_engine.matching.rules import detect_gender
from ai_engine.matching.matcher import match_product

def process_image(image, products):
    """
    products = [
      {"id": 1, "name": "...", "stock": 5},
      ...
    ]
    """

    # 1️⃣ OCR
    text = read_text(image)
    if not text.strip():
        return {"status": "no_text"}

    # 2️⃣ Gender
    gender = detect_gender(text)

    # 3️⃣ Matching
    matches = match_product(text, products)

    best, score = matches[0]

    # 4️⃣ Business logic
    if score >= 0.35:
        if best["stock"] > 0:
            return {
                "status": "found",
                "product": best,
                "gender": gender,
                "confidence": score,
                "ocr_text": text
            }
        else:
            return {
                "status": "out_of_stock",
                "product": best,
                "recommendations": matches[1:4],
                "gender": gender
            }
    else:
        return {
            "status": "unknown",
            "recommendations": matches[:5],
            "gender": gender,
            "ocr_text": text
        }
