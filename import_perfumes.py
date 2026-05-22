# import_perfumes.py
import os
import django
import pandas as pd
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_parfum.settings')
django.setup()

from products.models import Product, Category

mens_path = "ebay_mens_perfume.csv"
womens_path = "ebay_womens_perfume.csv"

mens_df = pd.read_csv(mens_path)
womens_df = pd.read_csv(womens_path)

# Fonction d'importation
def import_perfumes(df, category_name):
    category, _ = Category.objects.get_or_create(name=category_name)

    for _, row in df.iterrows():
        # Nom du produit
        name = row.get("title") if pd.notna(row.get("title")) else "Unknown"

        # Prix (float)
        try:
            price = float(row.get("price", 0.0))
        except (ValueError, TypeError):
            price = 0.0

        # Stock (int)
        try:
            stock = int(row.get("available", 0) if pd.notna(row.get("available")) else 0)
        except (ValueError, TypeError):
            stock = 0

        # Description
        brand = row.get("brand") if pd.notna(row.get("brand")) else ""
        type_ = row.get("type") if pd.notna(row.get("type")) else ""
        location = row.get("itemLocation") if pd.notna(row.get("itemLocation")) else ""
        description = f"Brand: {brand} | Type: {type_} | Location: {location}"

        # Création du produit dans la base
        Product.objects.create(
            category=category,
            name=name,
            price=price,
            description=description,
            stock=stock
        )

# Importer les parfums homme et femme
import_perfumes(mens_df, "Parfums Homme")
import_perfumes(womens_df, "Parfums Femme")

print("✅ Importation terminée avec succès !")
