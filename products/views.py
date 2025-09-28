from django.shortcuts import get_object_or_404, render
from django.views import View
from .models import Product

# List all products
class ProductListView(View):
    def get(self, request):
        products = Product.objects.all()
        context = {'products': products}
        return render(request, 'products/product_list.html', context)

# Show single product details
class ProductDetailView(View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        context = {'product': product}
        return render(request, 'products/product_detail.html', context)
