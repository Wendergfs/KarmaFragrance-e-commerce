from sklearn.metrics.pairwise import cosine_similarity
from .embedder import embed_text
from .rules import clean_text

def match_product(ocr_text, products):
    query_vec = embed_text(clean_text(ocr_text))

    scored = []
    for p in products:
        vec = embed_text(clean_text(p["name"]))
        score = cosine_similarity([query_vec], [vec])[0][0]
        scored.append((p, float(score)))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored
