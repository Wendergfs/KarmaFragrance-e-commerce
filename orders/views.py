from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Order
from cart.models import Cart

# List all orders for the logged-in user
@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/order_list.html', {'orders': orders})

# Create a new order from cart
@login_required
def create_order(request):
    cart = Cart.objects.get(user=request.user)
    if cart.items.exists():
        order = Order.objects.create(user=request.user)
        for item in cart.items.all():
            order.items.create(product=item.product, quantity=item.quantity)
        cart.items.all().delete()  # Clear the cart
        return redirect('order_list')
    return redirect('cart_detail')
