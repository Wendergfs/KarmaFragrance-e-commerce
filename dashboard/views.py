# dashboard/views.py  (only the dashboard_home shown/modified)
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Sum, F
from datetime import timedelta
import csv
from django.http import HttpResponse, JsonResponse

from dashboard.forms import ProductForm, UserForm
from orders.forms import OrderForm, OrderItemFormSet
from products.models import Product
from orders.models import Order, OrderItem
from django.forms import inlineformset_factory
from datetime import datetime, timedelta
User = get_user_model()

def staff_required(view_func):
    return login_required(user_passes_test(lambda u: u.is_staff)(view_func))

# dashboard/views.py (dans dashboard_home)
@staff_required
def dashboard_home(request):
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_users = User.objects.count()
    recent_orders = Order.objects.order_by("-created_at")[:8]

    # exemple top_products — adapte si tu l'as déjà calculé différemment
    top_products = (
        OrderItem.objects
        .values("product__name", "product__pk")
        .annotate(total_qty=Sum("quantity"))
        .order_by("-total_qty")[:5]
    )
    # normalise structure pour le template (pour ton code existant)
    top_products = [
        {"product_name": t["product__name"], "product_pk": t["product__pk"], "total_qty": t["total_qty"]}
        for t in top_products
    ]

    context = {
        # deux noms fournis : total_* et product_count etc.
        "total_products": total_products,
        "product_count": total_products,
        "total_orders": total_orders,
        "order_count": total_orders,
        "total_users": total_users,
        "user_count": total_users,
        "recent_orders": recent_orders,
        "top_products": top_products,
        # filtres éventuels
        "filter_user": request.GET.get("user",""),
        "filter_status": request.GET.get("status",""),
        "filter_date_from": request.GET.get("date_from",""),
        "filter_date_to": request.GET.get("date_to",""),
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

    OrderItemFormSet = inlineformset_factory(
        Order, OrderItem,
        fields=('product', 'quantity'),
        extra=0, can_delete=True
    )

    form = OrderForm(request.POST or None, instance=order)
    formset = OrderItemFormSet(request.POST or None, instance=order)

    if request.method == "POST":
        # DEBUG: print POST payload and management form values
        print("=== DEBUG order_edit POST ===")
        print("POST keys:", list(request.POST.keys()))
        # Print management values if present
        for k in ['form-TOTAL_FORMS','form-INITIAL_FORMS','form-MIN_NUM_FORMS','form-MAX_NUM_FORMS']:
            print(k, "=>", request.POST.get(k))

        if form.is_valid() and formset.is_valid():
            # Save order first to ensure pk
            order = form.save()
            total = 0
            items = formset.save(commit=False)
            for item in items:
                item.order = order
                item.price = item.product.price
                item.save()
                total += item.total_price
            # delete removed
            for obj in formset.deleted_objects:
                obj.delete()
            order.total_price = total
            order.save()
            messages.success(request, "✅ Order updated successfully!")
            return redirect("dashboard:order_list")
        else:
            # show errors to user and print to console
            messages.error(request, "Le formulaire contient des erreurs. Voir console du serveur pour détails.")
            print("Order form valid? ", form.is_valid())
            print("Order form errors:", form.errors)
            print("Order form non-field errors:", form.non_field_errors())
            print("Formset valid? ", formset.is_valid())
            print("Formset management form cleaned_data (if available):")
            try:
                mg = formset.management_form.cleaned_data
                print(mg)
            except Exception as e:
                print("Cannot read management_form.cleaned_data:", e)
            print("Formset non-form errors:", formset.non_form_errors())
            print("Formset errors per form:")
            for i, f_err in enumerate(formset.errors):
                print(f" - form index {i} errors:", f_err)
            # Also print each item's POST values for clarity
            for key in request.POST.keys():
                if key.startswith('form-'):
                    print(key, "=", request.POST.get(key))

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
import csv
from django.http import HttpResponse
from django.db.models import Sum, F
from django.utils import timezone
# (assure-toi d'avoir les imports existants en haut du fichier)

# dashboard/views.py (ajoute/imports si besoin)
from django.http import HttpResponse
from django.utils import timezone
import csv

# helper pour parser datetime-local like "2025-12-01T02:50"
def parse_datetime_local(s):
    if not s:
        return None
    try:
        # handle strings like "2025-12-01T02:50" or "2025-12-01T02:50:00"
        dt = datetime.datetime.fromisoformat(s)
        # if naive, make it timezone-aware using settings timezone
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt, timezone.get_current_timezone())
        return dt
    except Exception:
        return None

@staff_required

def export_orders_csv(request):
    """
    Export all orders into a CSV file (no filters).
    Optimisation : on récupère d'abord les orders, puis les OrderItems liés
    en une seconde requête, puis on assemble en mémoire.
    """
    qs = Order.objects.select_related("user").order_by("-created_at")

    # ids list
    order_ids = list(qs.values_list("pk", flat=True))

    # récupère les items liés en une seule requête, charge le produit si existant
    items_qs = OrderItem.objects.filter(order_id__in=order_ids).select_related("product")

    # mapping order_id -> [items]
    items_by_order = {}
    for it in items_qs:
        items_by_order.setdefault(it.order_id, []).append(it)

    now = timezone.now().strftime("%Y%m%d_%H%M%S")
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="orders_{now}.csv"'

    writer = csv.writer(response)
    writer.writerow(["order_id", "user", "status", "created_at", "total_price", "items"])

    for order in qs:
        items = items_by_order.get(order.pk, [])
        items_list = []
        for it in items:
            prod_name = getattr(it.product, "name", "") if getattr(it, "product", None) else ""
            qty = getattr(it, "quantity", "")
            items_list.append(f"{qty}×{prod_name}")
        items_str = " | ".join(items_list)

        writer.writerow([
            order.pk,
            order.user.username if order.user else "",
            order.status,
            order.created_at.isoformat() if getattr(order, "created_at", None) else "",
            f"{order.total_price:.2f}" if getattr(order, "total_price", None) is not None else "",
            items_str
        ])

    return response

from django.db.models import Count
from django.db.models.functions import TruncHour

@staff_required
def orders_hourly_data(request):
    # last 24 hours
    now = timezone.now()
    start = now - timedelta(hours=23)
    qs = (
        Order.objects
        .filter(created_at__gte=start)
        .annotate(hour=TruncHour('created_at'))
        .values('hour')
        .annotate(count=Count('id'))
        .order_by('hour')
    )
    # Format for JSON
    labels = []
    data = []
    for r in qs:
        h = r['hour']
        labels.append(h.strftime("%Y-%m-%d %H:00"))
        data.append(r['count'])
    return JsonResponse({"labels": labels, "data": data})
