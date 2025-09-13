# Import necessary modules from Django and the current app
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum
from .models import Ingredient, InventoryBatch, StockTransaction
from .forms import ReceiveBatchForm, WasteForm
from .services import log_waste
from django.utils import timezone
from django.contrib.auth.decorators import login_required

# --- View Functions ---

@login_required
def ingredients(request):
    """
    Displays a list of all ingredients with their available quantities.
    It also indicates if an ingredient is low on stock based on its threshold.
    """
    rows = []
    # Loop through all ingredients, ordered by name.
    for ing in Ingredient.objects.filter(restaurant=request.user.restaurant).order_by("name"):
        available = ing.available_quantity()
        # Check if the ingredient is low in stock.
        is_low = ing.low_stock_threshold and available <= ing.low_stock_threshold
        rows.append((ing, available, is_low))
    
    # Render the template with the ingredient data.
    return render(request, "inventory/ingredients.html", {"rows": rows})

@login_required
def receive(request):
    """
    Handles the process of receiving a new batch of an ingredient.
    
    If the request is a POST, it processes the submitted form.
    If it's a GET request, it displays an empty form.
    """
    if request.method == "POST":
        form = ReceiveBatchForm(request.POST)
        if form.is_valid():
            # Extract data from the cleaned form.
            ing = form.cleaned_data["ingredient"]
            qty = form.cleaned_data["quantity_received"]
            unit_cost = form.cleaned_data["unit_cost"]
            expiry = form.cleaned_data["expiry_date"]
            
            # Create a new InventoryBatch for the received ingredient.
            batch = InventoryBatch.objects.create(
                restaurant=request.user.restaurant,
                ingredient=ing,
                quantity_received=qty,
                quantity_remaining=qty,
                unit_cost=unit_cost,
                expiry_date=expiry,
            )
            
            # Create a stock transaction to record the purchase.
            StockTransaction.objects.create(
                restaurant=request.user.restaurant,
                ingredient=ing, batch=batch, kind=StockTransaction.PURCHASE,
                quantity=qty, unit_cost=unit_cost, reason="Received batch"
            )
            
            # Display a success message to the user.
            messages.success(request, f"Received {qty} {ing.base_unit} of {ing.name}.")
            # Redirect to the main ingredients list.
            return redirect("inventory:ingredients")
    else:
        # If it's a GET request, create an empty form instance.
        form = ReceiveBatchForm()
        
    # Render the template with the form.
    return render(request, "inventory/receive.html", {"form": form})

@login_required
def waste(request):
    """
    Handles the process of logging wasted ingredients.
    
    If the request is a POST, it processes the submitted form.
    If it's a GET request, it displays an empty form.
    """
    if request.method == "POST":
        form = WasteForm(request.POST)
        if form.is_valid():
            # Extract data from the cleaned form.
            ing = form.cleaned_data["ingredient"]
            qty = form.cleaned_data["quantity"]
            reason = form.cleaned_data["reason"]
            note = form.cleaned_data["note"]
            
            # Use the log_waste service function to handle the logic of logging waste.
            taken = log_waste(request.user.restaurant, ing, qty, reason, note=note)
            
            # Display a success message.
            messages.success(request, f"Waste logged: {taken} {ing.base_unit} {ing.name}.")
            # Redirect to the main ingredients list.
            return redirect("inventory:ingredients")
    else:
        # If it's a GET request, create an empty form instance.
        form = WasteForm()
        
    # Render the template with the form.
    return render(request, "inventory/waste.html", {"form": form})