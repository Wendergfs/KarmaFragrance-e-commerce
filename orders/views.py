# orders/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from cart.models import Cart, CartItem
from .models import Order, OrderItem
from django.contrib import messages

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/order_list.html', {'orders': orders})

@login_required
def create_order(request):
    cart = Cart.objects.get(user=request.user)
    if cart.items.exists():
        order = Order.objects.create(user=request.user)
        for item in cart.items.all():
            order.items.create(product=item.product, quantity=item.quantity)
        cart.items.all().delete()
        return redirect('orders:order_list')
    return redirect('cart:cart_detail')
@login_required
def checkout_view(request):
    cart = get_object_or_404(Cart, user=request.user, is_active=True)
    if not cart.items.exists():
        messages.warning(request, "Your cart is empty!")
        return redirect('cart:cart_detail')

    if request.method == "POST":
        order = Order.objects.create(user=request.user)
        total = 0
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )
            total += item.subtotal()
        order.total_price = total
        order.save()

        # Empty the cart
        cart.items.all().delete()
        cart.is_active = False
        cart.save()

        messages.success(request, f"Order #{order.id} created successfully!")
        return redirect('orders:order_confirmation', order_id=order.id)

    return render(request, "orders/checkout.html", {
        "cart_items": cart.items.all(),
        "cart_total": cart.total_price()
    })

@login_required
def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "orders/order_confirmation.html", {"order": order})