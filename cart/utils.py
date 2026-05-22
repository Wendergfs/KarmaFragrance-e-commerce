from django.conf import settings
from .models import Cart, CartItem
from products.models import Product

def get_or_create_cart(request):
    """
    Récupère ou crée le panier pour l'utilisateur connecté.
    """
    if not request.user.is_authenticated:
        # Rediriger vers login si l’utilisateur n’est pas connecté
        return None

    cart, created = Cart.objects.get_or_create(user=request.user, is_active=True)
    return cart

def add_product_to_cart(cart, product_id, quantity=1):
    """
    Ajoute un produit au panier (ou augmente sa quantité).
    """
    product = Product.objects.get(id=product_id)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    return cart

def remove_product_from_cart(cart, product_id):
    """
    Supprime un produit du panier.
    """
    CartItem.objects.filter(cart=cart, product_id=product_id).delete()

def clear_cart(cart):
    """
    Vide complètement le panier.
    """
    cart.items.all().delete()
