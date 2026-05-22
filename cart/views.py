from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from decimal import Decimal
from orders.models import Order, OrderItem
from products.models import Product
from .models import Cart, CartItem
from .utils import get_or_create_cart, add_product_to_cart, remove_product_from_cart, clear_cart
from django.http import JsonResponse, HttpResponseBadRequest
from django.db.models import Sum
import json

@login_required
def cart_detail_view(request):
    cart = get_or_create_cart(request)
    cart_items = []
    cart_total = Decimal('0.00')

    if cart:
        # select_related pour éviter trop de requêtes
        items_qs = cart.cart_items.select_related('product').all()
        for item in items_qs:
            # protéger si product.price est None
            price = item.product.price or Decimal('0.00')
            item_total = (price * item.quantity)
            cart_total += item_total

            cart_items.append({
                'id': item.id,
                'product': item.product,
                'quantity': item.quantity,
                # clefs explicites utilisées dans le template corrigé
                'unit_price': price,
                'total_price': item_total,
            })

    context = {
        'cart_items': cart_items,
        'cart_total': cart_total,
    }
    return render(request, "cart/cart_detail.html", context)

@login_required
def add_to_cart(request, product_id):
    if request.method != 'POST':
        return HttpResponseBadRequest()

    # read quantity (JSON or form)
    qty = 1
    try:
        if request.content_type == 'application/json':
            payload = json.loads(request.body.decode('utf-8') or "{}")
            qty = int(payload.get('quantity', 1))
        else:
            qty = int(request.POST.get('quantity', 1))
    except Exception:
        qty = 1

    cart = get_or_create_cart(request)
    if not cart:
        if request.headers.get('Accept') == 'application/json':
            return JsonResponse({'success': False, 'error': 'No cart'}, status=400)
        messages.error(request, "You must be logged in to add items to the cart.")
        return redirect('login')

    add_product_to_cart(cart, product_id, quantity=qty)

    # compute new cart count
    total = cart.cart_items.aggregate(total=Sum('quantity'))['total'] or 0

    if request.headers.get('Accept') == 'application/json' or request.content_type == 'application/json':
        return JsonResponse({'success': True, 'cart_count': int(total)})
    messages.success(request, "Product added to cart.")
    return redirect('products:product_list')

@login_required
def remove_from_cart(request, product_id):
    cart = get_or_create_cart(request)
    if cart:
        remove_product_from_cart(cart, product_id)
        messages.success(request, "Product removed from cart!")
    return redirect('cart:cart_detail')

@login_required
def clear_cart_view(request):
    cart = get_or_create_cart(request)
    if cart:
        clear_cart(cart)
        messages.success(request, "Cart cleared successfully!")
    return redirect('cart:cart_detail')

@login_required
def checkout_view(request):
    try:
        cart = Cart.objects.get(user=request.user, is_active=True)
    except Cart.DoesNotExist:
        messages.warning(request, "Your cart is empty.")
        return redirect('cart:cart_detail')

    cart_items = cart.cart_items.all()
    # Calculer total pour chaque item et total du panier
    items_with_total = []
    cart_total = 0
    for item in cart_items:
        item_total = item.quantity * item.product.price
        cart_total += item_total
        items_with_total.append({
            'product': item.product,
            'quantity': item.quantity,
            'total': item_total
        })

    if request.method == "POST":
        order = Order.objects.create(user=request.user, total_price=cart_total)
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )
        # Vider le panier
        cart.cart_items.all().delete()
        cart.is_active = False
        cart.save()

        messages.success(request, f"Order #{order.id} created successfully!")
        return redirect('orders:order_confirmation', order_id=order.id)

    return render(request, "cart/checkout.html", {
        "cart_items": items_with_total,
        "cart_total": cart_total
    })
