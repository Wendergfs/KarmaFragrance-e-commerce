import cv2

from ai_engine.detection.detector import PerfumeDetector
from ai_engine.ocr.ocr_engine import PerfumeOCR
from ai_engine.bottle_recongnition.matcher import match_bottle
from ai_engine.karmabot.engine import karmabot_from_ocr


def main():
    print("🚀 KarmaDetector caméra démarré")

    detector = PerfumeDetector("runs/detect/train4/weights/best.pt")
    ocr = PerfumeOCR()

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("❌ Impossible d’ouvrir la caméra")
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        detections = detector.detect(frame)

        for det in detections:
            if det["label"] != "bottle":
                continue

            x1, y1, x2, y2 = det["bbox"]
            crop = frame[y1:y2, x1:x2]

            if crop.size == 0:
                continue

            # 🔍 IMAGE → CLIP
            bottle_match = match_bottle(crop)

            # 🔤 OCR backup
            ocr_text = ocr.read_text(crop)

            # 🧠 décision
            if bottle_match["score"] > 0.65:
                query = bottle_match["name"]
                detected_by = "IMAGE"
            else:
                query = ocr_text
                detected_by = "OCR"

            # 🤖 KarmaBot
            result = karmabot_from_ocr(query)

            # 🎨 affichage
            label = f"{result['brand']} | {result['name']} ({detected_by})"
            score = f"{result['score']:.2f}"

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                frame,
                label,
                (x1, y1 - 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )
            cv2.putText(
                frame,
                f"Score: {score}",
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 200, 255),
                2
            )

        cv2.imshow("KarmaDetector Live", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("👋 Caméra arrêtée")


if __name__ == "__main__":
    main()
