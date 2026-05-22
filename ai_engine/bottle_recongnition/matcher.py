import torch
import clip
import numpy as np
import cv2
from PIL import Image
import joblib

device = "cuda" if torch.cuda.is_available() else "cpu"

model, preprocess = clip.load("ViT-B/32", device=device)

# Charger l'index CLIP
index = joblib.load("ai_engine/bottle_recognition/index.pkl")
embeddings = np.array(index["embeddings"])
metadata = index["meta"]

def match_bottle(image_np, top_k=3):
    """
    image_np : numpy array (OpenCV BGR)
    """

    # OpenCV (BGR) → PIL (RGB)
    image_rgb = cv2.cvtColor(image_np, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(image_rgb)

    image = preprocess(pil_image).unsqueeze(0).to(device)

    with torch.no_grad():
        image_emb = model.encode_image(image)
        image_emb /= image_emb.norm(dim=-1, keepdim=True)

    sims = (image_emb.cpu().numpy() @ embeddings.T)[0]
    top_idx = sims.argsort()[::-1][:top_k]

    results = []
    for i in top_idx:
        results.append({
            "brand": metadata[i]["Brand"],
            "perfume": metadata[i]["Perfume"],
            "gender": metadata[i].get("Gender"),
            "score": float(sims[i])
        })

    return results
