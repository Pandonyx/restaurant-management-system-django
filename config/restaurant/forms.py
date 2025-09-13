# Import necessary modules from Django
from django import forms
from .models import MenuItem

# --- Restaurant Forms ---

class AddToOrderForm(forms.Form):
    """
    A form for adding a menu item to an existing order.
    This is typically used on the order detail page.
    """
    # A dropdown field to select a menu item.
    # The queryset is filtered to only show items that are currently available.
    item = forms.ModelChoiceField(
        queryset=MenuItem.objects.filter(available=True),
        label="Menu Item"
    )
    
    # A field for specifying the quantity of the item to add.
    # It has a minimum value of 1 and an initial value of 1.
    quantity = forms.IntegerField(min_value=1, initial=1)
