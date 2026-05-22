# products/urls.py
from django.urls import path
from .views import ProductListView, ProductDetailView, add_to_cart
from . import views

app_name = "products"  # ✅ helps avoid conflicts if multiple apps use same view names

urlpatterns = [
    # List all products
    path("", ProductListView.as_view(), name="product-list"),
    path('', views.ProductListView.as_view(), name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    # Product details
    path("<int:pk>/", ProductDetailView.as_view(), name="product-detail"),

    # Add product to cart
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
]
