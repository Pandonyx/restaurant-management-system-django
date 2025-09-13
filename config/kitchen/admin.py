# Import necessary modules from Django
from django.contrib import admin
from .models import KitchenTicket

# --- Admin Site Configuration for KitchenTicket ---

# The @admin.register decorator is a clean way to register a model with the admin site
# and define a custom admin class for it at the same time.
@admin.register(KitchenTicket)
class KitchenTicketAdmin(admin.ModelAdmin):
    """
    Customizes the appearance and behavior of the KitchenTicket model in the Django admin interface.
    """
    # 'list_display' specifies which fields to show on the main list view for kitchen tickets.
    # This provides a quick overview of each ticket.
    list_display = ('order_item', 'status', 'priority', 'created_at')
    
    # 'list_filter' adds a sidebar that allows filtering the list of tickets by their status.
    # This is useful for quickly finding all 'PENDING', 'COOKING', or 'READY' tickets.
    list_filter = ('status',)
