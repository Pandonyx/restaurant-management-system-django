from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum
from .models import Ingredient, InventoryBatch, StockTransaction
from .forms import ReceiveBatchForm, WasteForm
from .services import log_waste  # we wrote this earlier
from django.utils import timezone

def ingredients(request):
    rows = []
    for ing in Ingredient.objects.all().order_by("name"):
        available = ing.available_quantity()
        low = ing.low_stock_threshold and available <= ing.low_stock_threshold
        rows.append((ing, available, low))
    return render(request, "inventory/ingredients.html", {"rows": rows})

def receive(request):
    if request.method == "POST":
        form = ReceiveBatchForm(request.POST)
        if form.is_valid():
            ing = form.cleaned_data["ingredient"]
            qty = form.cleaned_data["quantity_received"]
            unit_cost = form.cleaned_data["unit_cost"]
            expiry = form.cleaned_data["expiry_date"]
            batch = InventoryBatch.objects.create(
                ingredient=ing,
                quantity_received=qty,
                quantity_remaining=qty,
                unit_cost=unit_cost,
                expiry_date=expiry,
            )
            StockTransaction.objects.create(
                ingredient=ing, batch=batch, kind=StockTransaction.PURCHASE,
                quantity=qty, unit_cost=unit_cost, reason="Received batch"
            )
            messages.success(request, f"Received {qty} {ing.base_unit} of {ing.name}.")
            return redirect("inventory:ingredients")
    else:
        form = ReceiveBatchForm()
    return render(request, "inventory/receive.html", {"form": form})

def waste(request):
    if request.method == "POST":
        form = WasteForm(request.POST)
        if form.is_valid():
            ing = form.cleaned_data["ingredient"]
            qty = form.cleaned_data["quantity"]
            reason = form.cleaned_data["reason"]
            note = form.cleaned_data["note"]
            taken = log_waste(ing, qty, reason, note=note)
            messages.success(request, f"Waste logged: {taken} {ing.base_unit} {ing.name}.")
            return redirect("inventory:ingredients")
    else:
        form = WasteForm()
    return render(request, "inventory/waste.html", {"form": form})
