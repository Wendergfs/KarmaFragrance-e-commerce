# cart/context_processors.py
from django.db.models import Sum
from .models import Cart, CartItem

def cart_item_count(request):
    """
    Retourne le nombre total d'articles (sum(quantity)) dans le panier actif de l'utilisateur.
    Renvoie 0 si l'utilisateur n'est pas authentifié ou s'il n'y a pas de panier.
    """
    try:
        if not request.user.is_authenticated:
            return {'cart_count': 0}

        cart = Cart.objects.filter(user=request.user, is_active=True).first()
        if not cart:
            return {'cart_count': 0}

        agg = CartItem.objects.filter(cart=cart).aggregate(total=Sum('quantity'))
        total = agg['total'] or 0
        return {'cart_count': int(total)}
    except Exception:
        # en cas d'erreur, retourne 0 pour ne pas casser les pages
        return {'cart_count': 0}
