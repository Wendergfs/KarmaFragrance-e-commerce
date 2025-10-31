from django import forms
from django.forms import inlineformset_factory
from .models import Order, OrderItem
from django.contrib.auth import get_user_model
from products.models import Product

User = get_user_model()

# Main Order form
class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['user', 'is_paid']  # Only fields that exist in Order
        widgets = {
            'user': forms.Select(attrs={'class': 'form-select'}),
            'is_paid': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

# OrderItem form for inline formset
class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']  # Fields exist in OrderItem
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }

# Inline formset to manage multiple items for an order
OrderItemFormSet = inlineformset_factory(
    Order,
    OrderItem,
    form=OrderItemForm,
    extra=1,
    can_delete=True
)
