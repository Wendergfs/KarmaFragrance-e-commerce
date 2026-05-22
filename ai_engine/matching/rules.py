import re

MALE_KEYWORDS = [
    "homme", "men", "man", "pour homme", "intense", "sport"
]

FEMALE_KEYWORDS = [
    "femme", "women", "woman", "pour femme", "rose", "floral"
]

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def detect_gender(text: str) -> str:
    for k in MALE_KEYWORDS:
        if k in text:
            return "male"
    for k in FEMALE_KEYWORDS:
        if k in text:
            return "female"
    return "unknown"
