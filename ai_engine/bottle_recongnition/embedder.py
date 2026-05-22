# ai_engine/bottle_recognition/embedder.py

import torch
import clip
import cv2
import numpy as np

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

model, preprocess = clip.load("ViT-B/32", device=DEVICE)


def image_to_embedding(image_bgr):
    """
    image_bgr : image OpenCV (BGR)
    retourne : vecteur numpy (512)
    """

    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    image_pil = preprocess(
        torch.tensor(image_rgb).permute(2, 0, 1)
    ).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        embedding = model.encode_image(image_pil)

    embedding = embedding / embedding.norm(dim=-1, keepdim=True)
    return embedding.cpu().numpy()[0]
