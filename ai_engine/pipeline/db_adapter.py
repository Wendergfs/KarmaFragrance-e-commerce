import os
import django

# 1️⃣ Initialiser Django AVANT TOUT
os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "ecommerce_parfum.settings"
)

django.setup()

# 2️⃣ Importer les modèles APRÈS setup
from products.models import Product


def get_products():
    products = []

    for p in Product.objects.all():
        products.append({
            "id": p.id,
            "name": p.name,
            "stock": getattr(p, "stock", 0)
        })

    return products
