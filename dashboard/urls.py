# dashboard/urls.py
from django.urls import path
from . import views

# ✅ App namespace for reverse URL lookups in templates
app_name = "dashboard"

urlpatterns = [
    # ===========================
    # 🏠 DASHBOARD HOME
    # ===========================
    path("", views.dashboard_home, name="home"),

    # ===========================
    # 🧴 PRODUCT MANAGEMENT
    # ===========================
    path("products/", views.product_list, name="product_list"),
    path("products/add/", views.product_create, name="product_create"),
    path("products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),

    # ===========================
    # 📦 ORDER MANAGEMENT
    # ===========================
    path("orders/", views.order_list, name="order_list"),
    path("orders/add/", views.order_create, name="order_create"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("orders/<int:pk>/edit/", views.order_edit, name="order_edit"),
    path("orders/<int:pk>/delete/", views.order_delete, name="order_delete"),

    # ===========================
    # 👤 USER MANAGEMENT
    # ===========================
    path("users/", views.user_list, name="user_list"),
    path("users/add/", views.user_create, name="user_create"),
    path("users/<int:pk>/", views.user_detail, name="user_detail"),
    path("users/<int:pk>/edit/", views.user_edit, name="user_edit"),
    path("users/<int:pk>/delete/", views.user_delete, name="user_delete"),
]
