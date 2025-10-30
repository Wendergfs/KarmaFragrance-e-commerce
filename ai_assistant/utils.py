import logging
from pathlib import Path
<<<<<<< HEAD
from django.conf import settings
from ultralytics import YOLO  # Ensure ultralytics is installed
from PIL import Image, UnidentifiedImageError
import io
import os
=======
from ultralytics import YOLO
from PIL import Image, UnidentifiedImageError
import io
import os
from django.conf import settings
>>>>>>> aziz

# === Logging setup ===
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    ch = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    ch.setFormatter(formatter)
    logger.addHandler(ch)

<<<<<<< HEAD
# === Load model safely ===
MODEL_PATH = r"C:\Users\user\Desktop\ecommerce_parfum\ai_assistant\models\ultralytics-main\examples\YOLOv8-Action-Recognition"  # Add the actual .pt file
DEVICE = "cpu"  # or "cuda" if you have GPU support

MODEL = None
if MODEL_PATH:
    if os.path.exists(MODEL_PATH):
        try:
            MODEL = YOLO(MODEL_PATH)
            logger.info(f"✅ YOLO model loaded from {MODEL_PATH} on {DEVICE}")
        except Exception as e:
            logger.error(f"❌ Failed to load YOLO model: {e}")
    else:
        logger.error(f"❌ Model file not found at: {MODEL_PATH}")
else:
    logger.error("❌ AI_ASSISTANT_MODEL_PATH not set in settings.py")


=======
MODEL_PATH = getattr(settings, "AI_ASSISTANT_MODEL_PATH", None)
DEVICE = getattr(settings, "AI_ASSISTANT_DEVICE", "cpu")
MODEL = None

if MODEL_PATH:
    MODEL_PATH = Path(MODEL_PATH)
    if MODEL_PATH.is_file():
        # Si le fichier existe déjà, on le charge
        MODEL = YOLO(str(MODEL_PATH))
        logger.info(f"✅ YOLO model loaded from {MODEL_PATH} on {DEVICE}")
    else:
        # Sinon, téléchargement automatique
        logger.warning(f"⚠️ Model file not found at {MODEL_PATH}, downloading yolov8n.pt...")
        try:
            model_tmp = YOLO("yolov8n.pt")  # télécharge depuis ultralytics
            MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)  # crée dossier si absent
            if not MODEL_PATH.exists():
                model_tmp.save(MODEL_PATH)  # sauvegarde uniquement si inexistant
            MODEL = model_tmp
            logger.info(f"✅ YOLO model downloaded and saved to {MODEL_PATH}")
        except Exception as e:
            logger.error(f"❌ Failed to download YOLO model: {e}")
else:
    logger.error("❌ AI_ASSISTANT_MODEL_PATH not set in settings.py")

>>>>>>> aziz
def predict_image_file(image_file):
    """
    Predict uploaded image (InMemoryUploadedFile) using YOLO model.
    Returns dict with predictions or error message.
    """
    if MODEL is None:
        logger.warning("YOLO model not loaded. Cannot predict.")
        return {"error": "YOLO model not loaded"}

    try:
        img_bytes = image_file.read()
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    except UnidentifiedImageError:
        logger.error("Uploaded file is not a valid image")
        return {"error": "Invalid image file"}
    except Exception as e:
        logger.error(f"Error reading image: {e}")
        return {"error": str(e)}

    try:
        results = MODEL.predict(img, device=DEVICE, verbose=False)
        predictions = []
        for r in results:
            for box in r.boxes.data.tolist():
                # box = [x1, y1, x2, y2, score, class]
                predictions.append({
                    "x1": box[0],
                    "y1": box[1],
                    "x2": box[2],
                    "y2": box[3],
                    "confidence": box[4],
                    "class": int(box[5])
                })
        return {"predictions": predictions}
    except Exception as e:
        logger.error(f"Error during prediction: {e}")
        return {"error": str(e)}
