# products/urls.py
from django.urls import path
from .views import ProductListView, ProductDetailView, add_to_cart  # add_to_cart must exist

urlpatterns = [
    path('', ProductListView.as_view(), name='product-list'),
    path('<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    path('add-to-cart/<int:pk>/', add_to_cart, name='add_to_cart'),  # function view
]
