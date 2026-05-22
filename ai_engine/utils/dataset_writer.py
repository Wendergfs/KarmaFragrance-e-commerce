import os
import cv2
import uuid

BASE_DIR = "dataset_classification/train"

def save_crop(image, label):
    if label is None:
        label = "unknown"

    folder = os.path.join(BASE_DIR, label)
    os.makedirs(folder, exist_ok=True)

    filename = f"{uuid.uuid4().hex}.jpg"
    path = os.path.join(folder, filename)

    cv2.imwrite(path, image)
    print(f"💾 Sauvegardé → {path}")
