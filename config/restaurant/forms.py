from django import forms
from .models import MenuItem

class AddToOrderForm(forms.Form):
    item = forms.ModelChoiceField(
        queryset=MenuItem.objects.filter(available=True),
        label="Menu Item"
    )
    quantity = forms.IntegerField(min_value=1, initial=1)
