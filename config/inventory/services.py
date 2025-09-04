from decimal import Decimal
from django.db import transaction
from django.db.models import F
from .models import Ingredient, InventoryBatch, StockTransaction, RecipeComponent

class InsufficientStock(Exception):
    pass

def consume_for_order_item(order_item):
    """
    Consume inventory for the given order_item using FIFO batches.
    Quantities = quantity_per_unit * order_item.quantity for each component.
    """
    components = RecipeComponent.objects.select_related('ingredient').filter(menu_item=order_item.item)

    if not components.exists():
        return  # no recipe defined → nothing to consume

    with transaction.atomic():
        # Check availability first
        for comp in components:
            needed = comp.quantity_per_unit * order_item.quantity
            if comp.ingredient.available_quantity() < needed:
                raise InsufficientStock(f"Not enough {comp.ingredient.name} for {order_item.item.name}")

        # Consume FIFO
        for comp in components:
            needed = comp.quantity_per_unit * order_item.quantity
            ingredient = comp.ingredient

            batches = list(
                ingredient.batches.filter(quantity_remaining__gt=0)
                .order_by('received_at','id')
                .select_for_update()  # lock rows for concurrency
            )
            remaining = Decimal(needed)

            for b in batches:
                if remaining <= 0:
                    break
                take = min(b.quantity_remaining, remaining)
                # decrement batch
                b.quantity_remaining = b.quantity_remaining - take
                b.save(update_fields=['quantity_remaining'])
                # transaction record
                StockTransaction.objects.create(
                    ingredient=ingredient,
                    batch=b,
                    kind=StockTransaction.SALE_CONSUME,
                    quantity=-take,               # outflow
                    unit_cost=b.unit_cost,
                    reason=f"OrderItem #{order_item.id} ({order_item.item.name})"
                )
                remaining -= take

            if remaining > 0:
                raise InsufficientStock(f"Stock ran out while consuming {ingredient.name}.")

def log_waste(ingredient, quantity, reason, batch=None, note=""):
    from .models import WasteLog, StockTransaction, InventoryBatch
    if batch is None:
        # try to pick the oldest with remaining
        batch = ingredient.batches.filter(quantity_remaining__gt=0).order_by('received_at','id').first()
    if not batch:
        raise InsufficientStock(f"No batch available to waste for {ingredient.name}")

    take = min(batch.quantity_remaining, quantity)
    batch.quantity_remaining -= take
    batch.save(update_fields=['quantity_remaining'])

    WasteLog.objects.create(ingredient=ingredient, batch=batch, quantity=take, reason=reason, note=note)
    StockTransaction.objects.create(
        ingredient=ingredient, batch=batch, kind=StockTransaction.WASTE,
        quantity=-take, unit_cost=batch.unit_cost, reason=f"Waste: {reason} {note}"
    )
    return take

