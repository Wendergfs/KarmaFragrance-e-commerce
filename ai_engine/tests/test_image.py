import cv2
from ai_engine.pipeline.image_pipeline import process_image

PRODUCTS = [
    {"id": 1, "name": "Dior Sauvage Eau de Parfum", "stock": 5},
    {"id": 2, "name": "Dior Homme Intense", "stock": 0},
    {"id": 3, "name": "YSL Libre", "stock": 8},
    {"id": 4, "name": "Chanel Coco Mademoiselle", "stock": 3},
]

img = cv2.imread("test_images/perfume.jpg")

result = process_image(img, PRODUCTS)
print(result)
