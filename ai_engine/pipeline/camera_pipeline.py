import cv2
from ai_engine.detection.detector import PerfumeDetector
from ai_engine.ocr.ocr_engine import PerfumeOCR
from ai_engine.utils.product_normalizer import normalize_product
from ai_engine.utils.dataset_writer import save_crop
from ai_engine.bottle_recongnition.matcher import match_bottle
from ai_engine.karmabot.engine import karmabot


import cv2

def smart_crop(frame, bbox, padding=0.1):
    """
    Crop intelligent centré pour OCR
    """
    h, w, _ = frame.shape
    x1, y1, x2, y2 = bbox

    bw = x2 - x1
    bh = y2 - y1

    pad_w = int(bw * padding)
    pad_h = int(bh * padding)

    cx1 = max(0, x1 + pad_w)
    cy1 = max(0, y1 + pad_h)
    cx2 = min(w, x2 - pad_w)
    cy2 = min(h, y2 - pad_h)

    crop = frame[cy1:cy2, cx1:cx2]

    if crop.size == 0:
        return None

    # Resize pour OCR
    crop = cv2.resize(crop, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)

    # Passage en gris
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

    # Amélioration contraste
    gray = cv2.equalizeHist(gray)

    return gray

def main():
    print("🚀 Démarrage caméra...")

    detector = PerfumeDetector(
        model_path="runs/detect/train4/weights/best.pt"
    )

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("❌ Impossible d’ouvrir la caméra")
        return

    print("✅ Caméra ouverte")
   

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Frame non reçue")
            break

        detections = detector.detect(frame)
        ocr = PerfumeOCR()
        # Dessin des détections
        for det in detections:
            if det["label"] != "bottle":
                continue

            crop = smart_crop(frame, det["bbox"])
            if crop is None:
                continue
            # 🔍 Reconnaissance visuelle de la bouteille
            matches = match_bottle(crop)

            if not matches:
                continue

            best_match = matches[0]
            product_slug = best_match["product"]
            confidence = best_match["score"]

            print("🔍 Bouteille reconnue :", product_slug, confidence)

            text = ocr.read_text(crop)
            product_name = normalize_product(text)
            save_crop(crop, product_name)
            # 🤖 Appel KarmaBot avec le produit détecté
            bot_result = karmabot(product_slug)

            print("🤖 KarmaBot :", bot_result)

            if product_name:
                save_crop(crop, product_name)
                print(f"🧠 Produit reconnu : {product_name}")
            else:
                save_crop(crop, "unknown")

            x1, y1, x2, y2 = det["bbox"]
            conf = det["confidence"]

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            cv2.putText(
                frame,
                f"{product_slug} ({confidence:.2f})",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2
            )


            cv2.imshow("OCR Crop", crop)

        cv2.imshow("Perfume AI", frame)

        # ⚠️ OBLIGATOIRE pour afficher la fenêtre
        if cv2.waitKey(1) & 0xFF == ord("q"):
            print("🛑 Arrêt demandé")
            break

    cap.release()
    cv2.destroyAllWindows()
    print("👋 Caméra fermée")

if __name__ == "__main__":
    main()
