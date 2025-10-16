from django.urls import path
from . import views


app_name = 'ai_assistant'


urlpatterns = [
path('', views.detections_list, name='list'),
path('detect/', views.detect_page, name='detect_page'),
path('api/detect/', views.api_detect, name='api_detect'),
]