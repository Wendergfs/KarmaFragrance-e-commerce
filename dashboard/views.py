# dashboard/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from dashboard.forms import ProductForm, UserForm
from orders.forms import OrderForm, OrderItemFormSet
from products.models import Product
from orders.models import Order, OrderItem
from django.forms import inlineformset_factory



User = get_user_model()


# ============================================
# 🧠 HELPER: Restrict Dashboard Access to Admins Only
# ============================================
def staff_required(view_func):
    """Only staff/admin users can access dashboard views."""
    return login_required(user_passes_test(lambda u: u.is_staff)(view_func))


# ============================================
# 🏠 DASHBOARD HOME
# ============================================
@staff_required
def dashboard_home(request):
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_users = User.objects.count()
    recent_orders = Order.objects.order_by("-created_at")[:5]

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
    products = Product.objects.all().order_by("name")
    return render(request, "dashboard/product_list.html", {"products": products})


@staff_required
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Product created successfully!")
            return redirect("dashboard:product_list")
        messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = ProductForm()
    return render(request, "dashboard/product_form.html", {"form": form, "title": "Add Product"})


@staff_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Product updated successfully!")
            return redirect("dashboard:product_list")
        messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = ProductForm(instance=product)
    return render(request, "dashboard/product_form.html", {"form": form, "title": "Edit Product"})


@staff_required
def product_delete(request, pk):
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
def order_create(request):
    """Create a new order with multiple items."""
    if request.method == "POST":
        form = OrderForm(request.POST)
        formset = OrderItemFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            order = form.save(commit=False)
            order.total_price = 0  # Will calculate total later
            order.save()

            total = 0
            for item in formset.save(commit=False):
                item.order = order
                item.price = item.product.price
                item.save()
                total += item.total_price
            order.total_price = total
            order.save()

            messages.success(request, "✅ Order created successfully!")
            return redirect("dashboard:order_list")
    else:
        form = OrderForm()
        formset = OrderItemFormSet()

    return render(request, "dashboard/order_create.html", {"form": form, "formset": formset})


@staff_required
def order_list(request):
    orders = Order.objects.select_related("user").order_by("-created_at")
    return render(request, "dashboard/order_list.html", {"orders": orders})


@staff_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, "dashboard/order_detail.html", {"order": order})


@staff_required
def order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        order.delete()
        messages.success(request, "🗑️ Order deleted successfully!")
        return redirect("dashboard:order_list")
    return render(request, "dashboard/order_delete.html", {"order": order})

@staff_required
def order_edit(request, pk):
    order = get_object_or_404(Order, pk=pk)

    # Create an inline formset for OrderItems
    OrderItemFormSet = inlineformset_factory(
        Order, OrderItem,
        fields=('product', 'quantity'),
        extra=0, can_delete=True
    )

    form = OrderForm(request.POST or None, instance=order)
    formset = OrderItemFormSet(request.POST or None, instance=order)

    if request.method == "POST":
        if form.is_valid() and formset.is_valid():
            order = form.save(commit=False)
            total = 0
            items = formset.save(commit=False)
            for item in items:
                item.order = order
                item.price = item.product.price
                item.save()
                total += item.total_price
            # Delete any removed items
            for obj in formset.deleted_objects:
                obj.delete()
            order.total_price = total
            order.save()
            messages.success(request, "✅ Order updated successfully!")
            return redirect("dashboard:order_list")

    context = {
        "form": form,
        "formset": formset,
        "order": order,
        "title": "Edit Order"
    }
    return render(request, "dashboard/order_edit.html", context)


# ============================================
# 👤 USER MANAGEMENT
# ============================================
@staff_required
def user_list(request):
    users = User.objects.all().order_by("username")
    return render(request, "dashboard/user_list.html", {"users": users})


@staff_required
def user_create(request):
    if request.method == "POST":
        form = UserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ User created successfully!")
            return redirect("dashboard:user_list")
        messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = UserForm()
    return render(request, "dashboard/user_form.html", {"form": form, "title": "Add User"})


@staff_required
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ User updated successfully!")
            return redirect("dashboard:user_list")
        messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = UserForm(instance=user)
    return render(request, "dashboard/user_form.html", {"form": form, "title": "Edit User"})


@staff_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        user.delete()
        messages.success(request, "🗑️ User deleted successfully!")
        return redirect("dashboard:user_list")
    return render(request, "dashboard/user_delete.html", {"user": user})


@staff_required
def user_detail(request, pk):
    user = get_object_or_404(User, pk=pk)
    return render(request, "dashboard/user_detail.html", {"user": user})
