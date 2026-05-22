from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

def match_product(ocr_text, product_names):
    emb1 = model.encode([ocr_text])
    emb2 = model.encode(product_names)
    scores = cosine_similarity(emb1, emb2)[0]
    return scores
