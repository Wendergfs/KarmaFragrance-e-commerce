from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Import views
from products.views import ProductListView, ProductDetailView
from cart.views import CartView, AddToCartView, RemoveFromCartView
from ai_assistant.views import ChatAIView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Home / Products
    path('', ProductListView.as_view(), name='product_list'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),

    # Cart
    path('cart/', CartView.as_view(), name='cart_detail'),
    path('cart/add/<int:product_id>/', AddToCartView.as_view(), name='add_to_cart'),
    path('cart/remove/<int:product_id>/', RemoveFromCartView.as_view(), name='remove_from_cart'),

    # Users
    path('api/users/', include('users.urls')),  # Make sure users/urls.py exists

    # AI Assistant
    path('ai/', ChatAIView.as_view(), name='chat_ai'),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
