# dashboard/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test

from products.models import Product
from orders.models import Order
from django.contrib.auth import get_user_model
from dashboard.forms import ProductForm  # Make sure you have this form

User = get_user_model()
# ============================================
# 🧠 HELPER: Restrict Dashboard Access to Admins Only
# ============================================

def staff_required(view_func):
    """
    Custom decorator to allow only staff/admin users to access dashboard views.
    Redirects non-staff users to home.
    """
    decorated_view_func = login_required(user_passes_test(lambda u: u.is_staff)(view_func))
    return decorated_view_func


# ============================================
# 🏠 DASHBOARD HOME
# ============================================

@staff_required
def dashboard_home(request):
    """
    Displays the main dashboard page with quick stats.
    """
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_users = User.objects.count()

    recent_orders = Order.objects.order_by("-created_at")[:5]  # latest 5 orders

    context = {
        "total_products": total_products,
        "total_orders": total_orders,
        "total_users": total_users,
        "recent_orders": recent_orders,
    }
    return render(request, "dashboard/home.html", context)


# ============================================
# 🧴 PRODUCT MANAGEMENT
# ============================================

@staff_required
def product_list(request):
    """
    Displays all products in the system for admin management.
    """
    products = Product.objects.all().order_by("name")
    return render(request, "dashboard/product_list.html", {"products": products})


@staff_required
def product_create(request):
    """
    Handles creation of a new product.
    """
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Product created successfully!")
            return redirect("dashboard:product_list")
        else:
            messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = ProductForm()

    return render(request, "dashboard/product_create.html", {"form": form})


@staff_required
def product_edit(request, pk):
    """
    Handles editing of an existing product.
    """
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Product updated successfully!")
            return redirect("dashboard:product_list")
        else:
            messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = ProductForm(instance=product)

    return render(request, "dashboard/product_edit.html", {"form": form, "product": product})


@staff_required
def product_delete(request, pk):
    """
    Handles deletion of a product (confirmation + deletion).
    """
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        product.delete()
        messages.success(request, "🗑️ Product deleted successfully!")
        return redirect("dashboard:product_list")

    return render(request, "dashboard/product_delete.html", {"product": product})


# ============================================
# 📦 ORDER MANAGEMENT
# ============================================

@staff_required
def order_list(request):
    """
    Displays all orders for the admin dashboard.
    """
    orders = Order.objects.select_related("user").order_by("-created_at")
    return render(request, "dashboard/order_list.html", {"orders": orders})


# ============================================
# 👤 USER MANAGEMENT
# ============================================

@staff_required
def user_list(request):
    """
    Displays all registered users.
    """
    users = User.objects.all().order_by("username")
    return render(request, "dashboard/user_list.html", {"users": users})
