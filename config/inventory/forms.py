# Import necessary modules from Django and the current app
from django import forms
from .models import Ingredient, WasteLog
from django.utils import timezone

# --- Inventory Forms ---

# This form is used for receiving new batches of ingredients into the inventory.
class ReceiveBatchForm(forms.Form):
    """
    A form for users to record the receipt of a new inventory batch.
    """
    # A dropdown field to select the ingredient being received.
    # The queryset determines the list of available ingredients.
    ingredient = forms.ModelChoiceField(queryset=Ingredient.objects.all())
    
    # A field for entering the quantity of the ingredient received.
    # The min_value ensures that the quantity cannot be negative.
    quantity_received = forms.DecimalField(min_value=0)
    
    # A field for entering the cost per unit of the ingredient.
    unit_cost = forms.DecimalField(min_value=0)
    
    # An optional field for the expiry date of the batch.
    # The widget is set to use the HTML5 'date' input type for a better user experience.
    expiry_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type":"date"}))

# This form is used for logging instances of ingredient waste.
class WasteForm(forms.Form):
    """
    A form for users to log ingredients that have been wasted.
    """
    # A dropdown field to select the ingredient that was wasted.
    ingredient = forms.ModelChoiceField(queryset=Ingredient.objects.all())
    
    # A field for entering the quantity of the wasted ingredient.
    # The min_value ensures that a positive quantity is entered.
    quantity = forms.DecimalField(min_value=0.01)
    
    # A dropdown field to select the reason for the waste.
    # The choices are populated from the REASONS constant in the WasteLog model.
    reason = forms.ChoiceField(choices=WasteLog.REASONS)
    
    # An optional text field for adding extra notes or details about the waste.
    note = forms.CharField(required=False)
