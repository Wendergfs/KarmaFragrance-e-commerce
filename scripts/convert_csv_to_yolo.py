import os
import pandas as pd
from pathlib import Path

# Load CSV
csv_path = "datasets/perfumes/annotations.csv"
df = pd.read_csv(csv_path)

# Output folder for labels
labels_dir = Path("datasets/perfumes/labels")
labels_dir.mkdir(parents=True, exist_ok=True)

# Get image sizes (needed for normalization)
from PIL import Image

for img_path, group in df.groupby("image_path"):
    img = Image.open(img_path)
    w, h = img.size
    label_file = labels_dir / (Path(img_path).stem + ".txt")

    with open(label_file, "w") as f:
        for _, row in group.iterrows():
            # Convert to YOLO format
            x_center = (row["xmin"] + row["xmax"]) / 2 / w
            y_center = (row["ymin"] + row["ymax"]) / 2 / h
            width = (row["xmax"] - row["xmin"]) / w
            height = (row["ymax"] - row["ymin"]) / h
            class_id = 0  # "perfume"
            f.write(f"{class_id} {x_center} {y_center} {width} {height}\n")
