from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Import views
from products.views import ProductListView, ProductDetailView
from cart.views import CartView, AddToCartView, RemoveFromCartView
from ai_assistant.views import ChatAIView
from users import views as user_views   # custom user views (login, register, etc.)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('products.urls')),  # <--- make sure this exists

    # Home / Products
    path('', ProductListView.as_view(), name='product_list'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),

    # Cart
    path('cart/', CartView.as_view(), name='cart_detail'),
    path('cart/add/<int:product_id>/', AddToCartView.as_view(), name='add_to_cart'),
    path('cart/remove/<int:product_id>/', RemoveFromCartView.as_view(), name='remove_from_cart'),

    # Users
    path("login/", user_views.login_view, name="login"),
    path("register/", user_views.register_view, name="register"),   # ✅ add register
    path("logout/", user_views.logout_view, name="logout"),         # ✅ add logout

    # Allauth (social login)
    path("accounts/", include("allauth.urls")),  # ✅ enables /accounts/google/login/, etc.

    # AI Assistant
    path('ai/', ChatAIView.as_view(), name='chat_ai'),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
