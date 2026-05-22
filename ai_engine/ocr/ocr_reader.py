import easyocr
import cv2
import numpy as np

# Initialisation du reader (UNE fois)
_reader = easyocr.Reader(['en'], gpu=False)

def read_text(image):
    """
    image : image OpenCV (numpy array)
    return : texte OCR concaténé
    """

    if image is None or image.size == 0:
        return ""

    # EasyOCR attend du RGB
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    results = _reader.readtext(image)

    texts = []
    for (_, text, confidence) in results:
        if confidence > 0.3:
            texts.append(text)

    return " ".join(texts)
