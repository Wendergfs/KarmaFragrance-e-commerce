# scripts/create_classes.py
import csv, os
in_csv = "perfumes_list.csv"
out = "dataset/classes.txt"
os.makedirs("dataset", exist_ok=True)
names=[]
with open(in_csv, newline='', encoding='utf-8') as f:
    reader=csv.DictReader(f)
    for r in reader:
        n = r.get("perfume_name") or r.get("name")
        if n:
            names.append(n.strip())
with open(out,"w",encoding="utf-8") as g:
    g.write("\n".join(names))
print("Wrote", len(names), "classes to", out)
