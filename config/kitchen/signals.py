# Import necessary modules and functions from Django and other apps
from django.db.models.signals import post_save
from django.dispatch import receiver
from restaurant.models import OrderItem
from .models import KitchenTicket
from inventory.services import consume_for_order_item, InsufficientStock

# --- Signal Handlers ---

# The @receiver decorator connects this function to the 'post_save' signal for the OrderItem model.
# This means that this function will be called every time an OrderItem is saved.
@receiver(post_save, sender=OrderItem)
def create_ticket_and_consume(sender, instance: OrderItem, created, **kwargs):
    """
    Signal handler that performs two main actions after an OrderItem is saved:
    1. Creates a KitchenTicket if one doesn't already exist for the OrderItem.
    2. Consumes the necessary ingredients from the inventory.
    """
    # 'get_or_create' is a convenient method that either retrieves an existing KitchenTicket
    # for the given OrderItem or creates a new one if it doesn't exist.
    # This ensures that every order item has a corresponding kitchen ticket.
    KitchenTicket.objects.get_or_create(order_item=instance)

    # This part of the logic handles inventory consumption.
    # For this simplified version, we only consume inventory when a new OrderItem is created.
    if created:
        try:
            # Call the service function from the 'inventory' app to consume ingredients.
            consume_for_order_item(instance)
        except InsufficientStock as e:
            # If there's not enough stock, the 'consume_for_order_item' function will raise
            # an InsufficientStock exception. Here, we simply re-raise the exception.
            # In a more complex application, you might want to handle this more gracefully,
            # for example, by marking the order as 'on hold' or notifying staff.
            raise
