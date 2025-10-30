from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.
    This allows us to easily add more fields later (e.g., phone, address).
    """
    email = models.EmailField(unique=True)

    # Optional extra fields for your e-commerce perfume app
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)

    # Permissions fields come from AbstractUser (is_staff, is_superuser, etc.)

    USERNAME_FIELD = 'email'          # Use email instead of username for login
    REQUIRED_FIELDS = ['username']    # Keep username as a secondary field

    def __str__(self):
        return self.email
