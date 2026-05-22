import re

def normalize_product(text: str):
    if not text:
        return None

    t = text.lower()

    rules = [
        (r"ck\s*one", "ck_one"),
        (r"sauvage", "dior_sauvage"),
        (r"bleu.*chanel", "bleu_chanel"),
        (r"chanel.*bleu", "bleu_chanel"),
    ]

    for pattern, name in rules:
        if re.search(pattern, t):
            return name

    return None
