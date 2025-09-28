from django.urls import path
from . import views

urlpatterns = [
    path('', views.ChatAIView.as_view(), name='chat-ai'),
]
