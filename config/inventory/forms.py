from django import forms
from .models import Ingredient, WasteLog
from django.utils import timezone

class ReceiveBatchForm(forms.Form):
    ingredient = forms.ModelChoiceField(queryset=Ingredient.objects.all())
    quantity_received = forms.DecimalField(min_value=0)
    unit_cost = forms.DecimalField(min_value=0)
    expiry_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type":"date"}))

class WasteForm(forms.Form):
    ingredient = forms.ModelChoiceField(queryset=Ingredient.objects.all())
    quantity = forms.DecimalField(min_value=0.01)
    reason = forms.ChoiceField(choices=WasteLog.REASONS)
    note = forms.CharField(required=False)
