# dashboard/urls.py
from django.urls import path
from . import views

# ✅ Application namespace
# This allows us to reference URLs as "dashboard:home", "dashboard:product_list", etc.
app_name = "dashboard"

urlpatterns = [
    # ===========================
    # 🏠 DASHBOARD HOME
    # ===========================
    path(
        "",
        views.dashboard_home,
        name="home",
    ),

    # ===========================
    # 🧴 PRODUCT MANAGEMENT
    # ===========================
    path(
        "products/",
        views.product_list,
        name="product_list",
    ),
    path(
        "products/add/",
        views.product_create,
        name="product_create",
    ),
    path(
        "products/<int:pk>/edit/",
        views.product_edit,
        name="product_edit",
    ),
    path(
        "products/<int:pk>/delete/",
        views.product_delete,
        name="product_delete",
    ),

    # ===========================
    # 📦 ORDER MANAGEMENT
    # ===========================
    path(
        "orders/",
        views.order_list,
        name="order_list",
    ),

    # ===========================
    # 👤 USER MANAGEMENT
    # ===========================
    path(
        "users/",
        views.user_list,
        name="user_list",
    ),
]
