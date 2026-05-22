from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

# Import views

from products.views import ProductListView, ProductDetailView
from cart.views import  cart_detail_view,add_to_cart,remove_from_cart,clear_cart_view

from ai_assistant.views import ChatAIView
from users import views as user_views   # custom user views (login, register, etc.)
from . import views

urlpatterns = [
    path("dashboard/", include(("dashboard.urls",'dashboard'), namespace="dashboard")),
    path("admin/", admin.site.urls),
    path('', include('users.urls')), 

    # Home / Products
    path("", views.home_view, name="home"),   
    path('', ProductListView.as_view(), name='product_list'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('products/', include('products.urls')),
        path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),


        # Cart
    path("cart/", include("cart.urls", namespace="cart")),
    path("cart/", cart_detail_view, name="cart_detail"),
    path("cart/add/<int:product_id>/", add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:product_id>/", remove_from_cart, name="remove_from_cart"),
    path("cart/clear/", clear_cart_view, name="clear_cart"),

    # Users
    path("login/", user_views.login_view, name="login"),
    path("register/", user_views.register_view, name="register"),
    path("logout/", user_views.logout_view, name="logout"),
    path("profile/", user_views.profile_view, name="profile"),
    path("profile/edit/", user_views.profile_edit, name="profile_edit"),


    # Allauth (social login)
    path("accounts/", include("allauth.urls")),

    # AI Assistant
    path('ai/', ChatAIView.as_view(), name='chat_ai'),
    path("api/", include("ai_api.urls")),
    path("karmabot/", views.karmabot_page, name="karmabot_page"),
    path("karmadetector/", views.karmadetector_page, name="karmadetector_page"),

    # ✅ Debug route to view base.html directly
    path("base/", TemplateView.as_view(template_name="base.html"), name="base"),
    
    path('orders/', include('orders.urls')),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
