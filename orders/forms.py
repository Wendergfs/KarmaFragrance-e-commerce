# orders/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import Order, OrderItem
from django.contrib.auth import get_user_model

User = get_user_model()

# orders/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import Order, OrderItem

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        # inclure le status pour pouvoir le modifier
        fields = ['user', 'status', 'is_paid']
        widgets = {
            'user': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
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
