# products/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View

from cart.utils import get_or_create_cart
from .models import Category, Product
from django.db.models import Q


# -----------------------------
# Class-based Views
# -----------------------------

# List all products
class ProductListView(View):
    def get(self, request):
        # --- Récupération des filtres ---
        query = request.GET.get('q', '').strip()
        category_id = request.GET.get('category', '').strip()
        min_price = request.GET.get('min_price', '').strip()
        max_price = request.GET.get('max_price', '').strip()

        # --- Base queryset ---
        products = Product.objects.all()

        # 🔍 Filtre texte
        if query:
            products = products.filter(
                Q(name__icontains=query) | Q(description__icontains=query)
            )

        # 🏷️ Filtre catégorie
        if category_id:
            products = products.filter(category_id=category_id)

        # 💰 Filtre prix min
        if min_price:
            try:
                products = products.filter(price__gte=float(min_price))
            except ValueError:
                pass

        # 💰 Filtre prix max
        if max_price:
            try:
                products = products.filter(price__lte=float(max_price))
            except ValueError:
                pass

        categories = Category.objects.all()

        context = {
            'products': products.order_by('price'),
            'categories': categories,
            'query': query,
            'selected_category': category_id,
            'min_price': min_price,
            'max_price': max_price,
        }
        return render(request, "products/product_list.html", context)

# Show single product details
class ProductDetailView(View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        context = {"product": product}
        return render(request, "products/product_detail.html", context)


# -----------------------------
# Function-based Views
# -----------------------------

def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)

    # TODO: Replace this with real cart logic (session/cart model)
    cart = request.session.get("cart", [])
    if pk not in cart:
        cart.append(pk)
    request.session["cart"] = cart

    return redirect("product-list")



def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'products/product_detail.html', {'product': product})
