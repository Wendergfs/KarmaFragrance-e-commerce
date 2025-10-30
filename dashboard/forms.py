# dashboard/forms.py
from django import forms
from products.models import Product

class ProductForm(forms.ModelForm):
    """
    Form used by the dashboard to create and edit products.
    """
    class Meta:
        model = Product
        fields = ["name", "description", "price", "image", "category", "stock"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "price": forms.NumberInput(attrs={"class": "form-control"}),
            "image": forms.FileInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "stock": forms.NumberInput(attrs={"class": "form-control"}),
        }
