from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from products.models import Product

# Display the cart
class CartView(View):
    def get(self, request):
        cart = request.session.get('cart', {})
        cart_items = []
        total_price = 0
        for product_id, quantity in cart.items():
            product = get_object_or_404(Product, pk=product_id)
            total_price += product.price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': product.price * quantity
            })
        context = {'cart_items': cart_items, 'total_price': total_price}
        return render(request, 'cart/cart.html', context)

# Add product to cart
class AddToCartView(View):
    def get(self, request, product_id):
        cart = request.session.get('cart', {})
        cart[str(product_id)] = cart.get(str(product_id), 0) + 1
        request.session['cart'] = cart
        return redirect('cart')

# Remove product from cart
class RemoveFromCartView(View):
    def get(self, request, product_id):
        cart = request.session.get('cart', {})
        if str(product_id) in cart:
            del cart[str(product_id)]
            request.session['cart'] = cart
        return redirect('cart')
