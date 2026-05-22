import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import os
import torch
from django.conf import settings
# 🔹 Chargement dataset
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

DATA_PATH = os.path.join(
    settings.BASE_DIR,
    "ai_engine",
    "data",
    "perfumes.csv"
)

df = pd.read_csv(DATA_PATH)


# 🔹 Modèle sémantique
model = SentenceTransformer("all-MiniLM-L6-v2", device=DEVICE)

# 🔹 Embeddings (chargés UNE FOIS)
embeddings = model.encode(df["text"].tolist(), show_progress_bar=True,convert_to_numpy=True)


def recommend_semantic(query, gender=None, top_n=5):
    q_emb = model.encode([query], convert_to_numpy=True)

    if gender:
        subset = df[df["Gender"] == gender]
        emb = embeddings[subset.index]
    else:
        subset = df
        emb = embeddings

    if len(subset) == 0:
        return pd.DataFrame()

    sims = cosine_similarity(q_emb, emb)[0]
    top_idx = sims.argsort()[::-1][:top_n]

    results = []
    for i in top_idx:
        idx = subset.index[i]
        results.append({
            "Brand": df.loc[idx, "Brand"],
            "Perfume": df.loc[idx, "Perfume"],
            "Score": round(float(sims[i]), 3)
        })

    return pd.DataFrame(results)


def generate_natural_response(user_query, results_df):
    top = results_df.iloc[0]
    others = results_df.iloc[1:3]

    response = (
        f"Pour ta recherche « {user_query} », je te recommande surtout "
        f"{top['Perfume'].replace('-', ' ').title()} de {top['Brand'].title()}.\n\n"
        f"C’est un parfum très cohérent avec ce que tu cherches."
    )

    if not others.empty:
        response += "\n\nTu pourrais aussi aimer :\n"
        for _, row in others.iterrows():
            response += f"- {row['Perfume'].replace('-', ' ').title()} ({row['Brand'].title()})\n"

    response += "\nTu veux quelque chose de plus intense, plus frais ou similaire ?"

    return response


def karmabot(user_text):
    gender = None
    if "femme" in user_text.lower():
        gender = "female"
    elif "homme" in user_text.lower():
        gender = "male"

    results = recommend_semantic(user_text, gender)

    if results.empty:
        return "Je n’ai rien trouvé de pertinent. Peux-tu préciser un peu ?"

    return generate_natural_response(user_text, results)
def karmabot_from_bottle(brand, perfume):
    row = df[
        (df["Brand"] == brand) &
        (df["Perfume"] == perfume)
    ].iloc[0]

    return {
        "brand": row["Brand"],
        "name": row["Perfume"],
        "gender": row["Gender"],
        "top_notes": row["Top"],
        "middle_notes": row["Middle"],
        "base_notes": row["Base"],
        "accords": [
            row["mainaccord1"],
            row["mainaccord2"],
            row["mainaccord3"],
        ]
    }
