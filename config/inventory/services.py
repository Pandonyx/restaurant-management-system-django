# Import necessary modules and classes
from decimal import Decimal
from django.db import transaction
from django.db.models import F
from .models import Ingredient, InventoryBatch, StockTransaction, RecipeComponent

# --- Custom Exception ---

class InsufficientStock(Exception):
    """
    Custom exception raised when there is not enough stock of an ingredient to fulfill an action.
    """
    pass

# --- Service Functions ---

@transaction.atomic
def consume_for_order_item(order_item):
    """
    Consumes inventory for a given order item based on its recipe, using a FIFO (First-In, First-Out) approach.
    
    This function is wrapped in a database transaction to ensure that all stock updates for an order
    are completed successfully, or none are, maintaining data integrity.
    """
    restaurant = order_item.order.restaurant
    # Retrieve all recipe components for the ordered menu item.
    components = RecipeComponent.objects.select_related('ingredient').filter(menu_item=order_item.item)

    # If the item has no recipe, there's nothing to consume.
    if not components.exists():
        return

    # --- Stock Availability Check ---
    # First, loop through all components to ensure there is enough stock for the entire order.
    # This prevents partial consumption if one ingredient is out of stock.
    for comp in components:
        needed = comp.quantity_per_unit * order_item.quantity
        if comp.ingredient.available_quantity() < needed:
            raise InsufficientStock(f"Not enough {comp.ingredient.name} for {order_item.item.name}")

    # --- Stock Consumption (FIFO) ---
    # If all ingredients are available, proceed with consumption.
    for comp in components:
        needed = comp.quantity_per_unit * order_item.quantity
        ingredient = comp.ingredient

        # Get all batches of the ingredient that have stock, ordered by received date (FIFO).
        # 'select_for_update()' locks the selected rows to prevent race conditions during concurrent transactions.
        batches = list(
            ingredient.batches.filter(quantity_remaining__gt=0, restaurant=restaurant)
            .order_by('received_at', 'id')
            .select_for_update()
        )
        remaining_to_consume = Decimal(needed)

        # Loop through the batches and consume the required quantity.
        for b in batches:
            if remaining_to_consume <= 0:
                break
            
            # Determine the amount to take from the current batch.
            take = min(b.quantity_remaining, remaining_to_consume)
            
            # Decrement the batch's remaining quantity and save the change.
            b.quantity_remaining -= take
            b.save(update_fields=['quantity_remaining'])
            
            # Create a stock transaction record for this consumption.
            StockTransaction.objects.create(
                restaurant=restaurant,
                ingredient=ingredient,
                batch=b,
                kind=StockTransaction.SALE_CONSUME,
                quantity=-take,  # Negative quantity for an outflow of stock.
                unit_cost=b.unit_cost,
                reason=f"OrderItem #{order_item.id} ({order_item.item.name})"
            )
            remaining_to_consume -= take

        # This check is a safeguard. If stock ran out unexpectedly, raise an error.
        if remaining_to_consume > 0:
            raise InsufficientStock(f"Stock ran out while consuming {ingredient.name}.")

@transaction.atomic
def log_waste(restaurant, ingredient, quantity, reason, batch=None, note=""):
    """
    Logs a waste event for a specific ingredient and creates a corresponding stock transaction.
    
    If a specific batch is not provided, it attempts to waste from the oldest available batch.
    """
    from .models import WasteLog, StockTransaction

    # If no batch is specified, find the oldest batch with remaining stock.
    if batch is None:
        batch = ingredient.batches.filter(quantity_remaining__gt=0, restaurant=restaurant).order_by('received_at', 'id').first()
    
    # If no batch is found, there is no stock to waste.
    if not batch:
        raise InsufficientStock(f"No batch available to waste for {ingredient.name}")

    # Determine the quantity to waste, ensuring it does not exceed the batch's remaining quantity.
    take = min(batch.quantity_remaining, quantity)
    
    # Decrement the batch's remaining quantity.
    batch.quantity_remaining -= take
    batch.save(update_fields=['quantity_remaining'])

    # Create a log entry for the waste event.
    WasteLog.objects.create(restaurant=restaurant, ingredient=ingredient, batch=batch, quantity=take, reason=reason, note=note)
    
    # Create a stock transaction to record the outflow of stock due to waste.
    StockTransaction.objects.create(
        restaurant=restaurant, ingredient=ingredient, batch=batch, kind=StockTransaction.WASTE,
        quantity=-take, unit_cost=batch.unit_cost, reason=f"Waste: {reason} {note}"
    )
    
    # Return the actual quantity that was wasted.
    return take