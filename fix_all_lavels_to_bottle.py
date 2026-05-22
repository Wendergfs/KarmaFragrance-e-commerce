from pathlib import Path

LABELS_DIR = Path("ai_engine/detection/dataset/labels")

count = 0
for txt in LABELS_DIR.rglob("*.txt"):
    lines = txt.read_text().splitlines()
    fixed = []

    for l in lines:
        parts = l.strip().split()
        if len(parts) == 5:
            parts[0] = "0"   # 🔥 force class = bottle
            fixed.append(" ".join(parts))
            count += 1

    txt.write_text("\n".join(fixed))

print(f"✅ {count} annotations corrigées → classe 0 (bottle)")
