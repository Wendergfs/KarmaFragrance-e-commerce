import os
import requests
import pandas as pd
import torch
import clip
import faiss
import numpy as np
import joblib
from PIL import Image

# ========================
# CONFIG
# ========================
CSV_PATH = "ai_engine/data/perfumes.csv"
CACHE_DIR = "ai_engine/bottle_recognition/image_cache"
OUT_DIR = "ai_engine/bottle_recognition"

os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

device = "cpu"  # volontairement CPU pour stabilité
model, preprocess = clip.load("ViT-B/32", device=device)

df = pd.read_csv(CSV_PATH)

embeddings = []
metadata = []

# ========================
# BUILD INDEX
# ========================
for i, row in df.iterrows():
    url = row.get("image_url")
    if not isinstance(url, str):
        continue

    try:
        img_path = os.path.join(CACHE_DIR, f"{i}.jpg")

        if not os.path.exists(img_path):
            r = requests.get(url, timeout=10)
            r.raise_for_status()
            with open(img_path, "wb") as f:
                f.write(r.content)

        image = preprocess(Image.open(img_path).convert("RGB")) \
                    .unsqueeze(0).to(device)

        with torch.no_grad():
            emb = model.encode_image(image)
            emb = emb / emb.norm(dim=-1, keepdim=True)

        embeddings.append(emb.cpu().numpy()[0])

        metadata.append({
            "brand": row.get("Brand"),
            "name": row.get("Perfume"),
            "gender": row.get("Gender", "unknown"),
            "image": img_path
        })

        print(f"✅ {row.get('Perfume')}")

    except Exception as e:
        print(f"❌ {row.get('Perfume')} : {e}")

# ========================
# SAVE FAISS INDEX
# ========================
embeddings = np.array(embeddings).astype("float32")
dim = embeddings.shape[1]

index = faiss.IndexFlatIP(dim)
index.add(embeddings)

faiss.write_index(index, os.path.join(OUT_DIR, "clip_index.faiss"))
joblib.dump(metadata, os.path.join(OUT_DIR, "metadata.pkl"))

print("🎉 Index CLIP bouteille créé avec succès")
