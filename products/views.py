# products/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from .models import Product


# -----------------------------
# Class-based Views
# -----------------------------

# List all products
class ProductListView(View):
    def get(self, request):
        products = Product.objects.all()
        context = {"products": products}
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
