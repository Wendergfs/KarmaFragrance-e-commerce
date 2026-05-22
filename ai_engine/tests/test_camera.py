import cv2
import os
from ai_engine.pipeline.camera_pipeline import process_frame

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
IMG_PATH = os.path.join(BASE_DIR, "test_images", "perfume.jpg")

img = cv2.imread(IMG_PATH)

if img is None:
    raise ValueError(f"Image introuvable : {IMG_PATH}")

products = [
    {"id": 1, "name": "Dior Sauvage Eau de Parfum", "stock": 5},
    {"id": 2, "name": "YSL Libre", "stock": 0},
    {"id": 3, "name": "Chanel Coco Mademoiselle", "stock": 2},
]

result = process_frame(img)

print(result)

#cap = cv2.VideoCapture(0)

#while True:
#    ret, frame = cap.read()
#    if not ret:
 #       break

  #  result = process_frame(frame, products)

   # if "product" in result:
   #     label = f"{result['product']['name']} | {result['gender']}"
    #    cv2.putText(
     #       frame,
#label,
     #       (30, 40),
     #       cv2.FONT_HERSHEY_SIMPLEX,
    #        1,
     #       (0, 255, 0),
     #       2
     #   )

   # cv2.imshow("Perfume AI", frame)

   # if cv2.waitKey(1) & 0xFF == ord("q"):
   #     break

#cap.release()
#cv2.destroyAllWindows()
