# Import necessary modules from Django and other apps
from django.db import models
from django.utils import timezone
from restaurant.models import OrderItem, Restaurant

# --- Kitchen Models ---

class KitchenTicket(models.Model):
    """
    Represents a single item from an order that needs to be prepared in the kitchen.
    Each ticket corresponds to one OrderItem.
    Each ticket is specific to a restaurant.
    """
    # Foreign key to the Restaurant model to ensure data isolation between tenants.
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    # A one-to-one relationship with the OrderItem model from the 'restaurant' app.
    # This means each order item has exactly one kitchen ticket.
    order_item = models.OneToOneField(OrderItem, on_delete=models.CASCADE, related_name='ticket')
    
    # Constants for the status of the kitchen ticket.
    PENDING, COOKING, READY = 'PENDING', 'COOKING', 'READY'
    STATUSES = [(PENDING, 'Pending'), (COOKING, 'Cooking'), (READY, 'Ready')]
    
    # The current status of the ticket in the kitchen's workflow.
    status = models.CharField(max_length=10, choices=STATUSES, default=PENDING)
    
    # A priority level for the ticket, where a lower number means higher priority.
    priority = models.PositiveIntegerField(default=3)  # e.g., 1=high, 5=low
    
    # Timestamps for tracking the ticket's progress.
    created_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(null=True, blank=True)  # When cooking starts
    finished_at = models.DateTimeField(null=True, blank=True) # When the item is ready

    def __str__(self):
        """
        String representation of the ticket, showing quantity, item name, table number, and status.
        Useful for display in the Django admin and for debugging.
        """
        oi = self.order_item
        return f"{oi.quantity}x {oi.item.name} for T{oi.order.table.number} [{self.status}]"

    @property
    def table_number(self):
        """
        A property to easily access the table number from the related order.
        """
        return self.order_item.order.table.number

    @property
    def dietary_labels(self):
        """
        A property to get a list of dietary tags associated with the order.
        This helps the kitchen staff to be aware of any special dietary requirements.
        """
        return [t.name for t in self.order_item.order.dietary_tags.all()]
