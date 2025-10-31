# dashboard/forms.py
from django import forms
from django.contrib.auth import get_user_model
from products.models import Product
from orders.models import Order, OrderItem
from django.forms.models import inlineformset_factory

User = get_user_model()


# ===========================
# 📦 ORDER FORMS
# ===========================
class OrderForm(forms.ModelForm):
    """
    Form for creating/editing an Order.
    Only user selection and is_paid status are directly editable.
    Products and quantities are handled via OrderItemFormSet.
    """
    class Meta:
        model = Order
        fields = ['user', 'is_paid']
        widgets = {
            'user': forms.Select(attrs={'class': 'form-select'}),
            'is_paid': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


# Inline formset for order items
OrderItemFormSet = inlineformset_factory(
    Order,
    OrderItem,
    fields=['product', 'quantity'],
    extra=1,
    can_delete=True,
    widgets={
        'product': forms.Select(attrs={'class': 'form-select'}),
        'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
    }
)


# ===========================
# 🧴 PRODUCT FORM
# ===========================
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "category", "price", "stock", "image"]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }


# ===========================
# 👤 USER FORM
# ===========================
class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), required=False)

    class Meta:
        model = User
        fields = ["username", "email", "is_staff", "is_active", "password"]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user
