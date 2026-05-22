from sentence_transformers import SentenceTransformer
import numpy as np

# ⚡ Le modèle est chargé UNE SEULE FOIS (important pour les performances)
_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed_text(text: str):
    """
    Transforme un texte en vecteur numérique (embedding)
    Retourne None si le texte est vide ou invalide
    """
    if not text or not isinstance(text, str):
        return None

    text = text.strip()
    if len(text) < 2:
        return None

    model = get_model()

    # encode retourne un np.array de shape (384,)
    embedding = model.encode(text, normalize_embeddings=True)

    # sécurité : garantir un array 1D float
    return np.array(embedding, dtype="float32")
