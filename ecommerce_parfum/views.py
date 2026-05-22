import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.views import View
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST


# Products
from products.models import Product

# Cart
from cart.models import Cart, CartItem

# AI Assistant
from django.conf import settings


# -------------------------------
# User Views
# -------------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("product_list")
        else:
            messages.error(request, "Invalid username or password")
    return render(request, "users/login.html")


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return redirect("register")

        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user,backend='django.contrib.auth.backends.ModelBackend')
        return redirect("product_list")

    return render(request, "users/register.html")


def logout_view(request):
    logout(request)
    return redirect("login")


# -------------------------------
# Product Views
# -------------------------------
class ProductListView(View):
    def get(self, request):
        products = Product.objects.all()
        return render(request, "products/product_list.html", {"products": products})


class ProductDetailView(View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        return render(request, "products/product_detail.html", {"product": product})


# -------------------------------
# Cart Views
# -------------------------------
@method_decorator(login_required, name="dispatch")
class CartView(View):
    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        items = cart.items.all()
        return render(request, "cart/cart_detail.html", {"cart_items": items})


@method_decorator(login_required, name="dispatch")
class AddToCartView(View):
    def get(self, request, product_id):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        product = get_object_or_404(Product, pk=product_id)

        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += 1
            item.save()

        messages.success(request, f"Added {product.name} to cart")
        return redirect("cart_detail")


@method_decorator(login_required, name="dispatch")
class RemoveFromCartView(View):
    def get(self, request, product_id):
        cart = get_object_or_404(Cart, user=request.user)
        item = get_object_or_404(CartItem, cart=cart, product_id=product_id)
        item.delete()
        messages.success(request, "Item removed from cart")
        return redirect("cart_detail")


# -------------------------------
# AI Assistant Views
# -------------------------------
class ChatAIView(View):
    def get(self, request):
        return render(request, "ai_assistant/chat.html")

    def post(self, request):
        message = request.POST.get("message", "")
        image_url = request.FILES.get("image")  # optional image upload

        files = {}
        data = {"message": message}

        if image_url:
            files["file"] = image_url.read()

        try:
            response = requests.post(
                settings.AI_ASSISTANT_API_URL,
                data=data,
                files=files if files else None,
                timeout=20
            )
            response.raise_for_status()
            response_data = response.json()
        except requests.RequestException as e:
            response_data = {"error": f"AI service unavailable: {str(e)}"}

        return JsonResponse(response_data)

def home_view(request):
    # safe detection: si le champ is_featured existe, on le filtre,
    # sinon on tombe sur un fallback générique (les 8 premiers produits).
    try:
        field_names = [f.name for f in Product._meta.get_fields()]
        if "is_featured" in field_names:
            featured_products = Product.objects.filter(is_featured=True)[:8]
        else:
            featured_products = Product.objects.all()[:8]
    except Exception:
        # en cas d'erreur DB inattendue, afficher quelque chose quand même
        featured_products = Product.objects.all()[:8]

    return render(request, "home.html", {
        "featured_products": featured_products
    })
@require_POST
def newsletter_subscribe(request):
    email = request.POST.get('email', '').strip()
    if email:
        # ici tu peux plus tard sauvegarder dans un modèle ou envoyer à un service
        messages.success(request, "Merci ! Votre email a été enregistré pour la newsletter.")
    else:
        messages.error(request, "Veuillez saisir une adresse email valide.")
    return redirect('home')

def karmabot_page(request):
    return render(request, "karmabot.html")

def karmadetector_page(request):
    return render(request, "karmadetector.html")
