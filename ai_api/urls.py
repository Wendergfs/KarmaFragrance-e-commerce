from django.urls import path
from .views import karmabot_api , karmadetector_api

urlpatterns = [
    path("karmabot/", karmabot_api, name="karmabot_api"),
    path("karmadetector/", karmadetector_api, name="karmadetector_api"),

]
