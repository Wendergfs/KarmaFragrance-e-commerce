# products/urls.py
from django.urls import path
from .views import ProductListView, ProductDetailView, add_to_cart

app_name = "products"  # ✅ helps avoid conflicts if multiple apps use same view names

urlpatterns = [
    # List all products
    path("", ProductListView.as_view(), name="product-list"),

    # Product details
    path("<int:pk>/", ProductDetailView.as_view(), name="product-detail"),

    # Add product to cart
    path("<int:pk>/add-to-cart/", add_to_cart, name="add-to-cart"),
]
