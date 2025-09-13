# Import necessary modules from Django and the current app
from django.contrib import admin
from .models import Ingredient, InventoryBatch, StockTransaction, WasteLog, RecipeComponent

# --- Admin Site Registrations ---

# The following lines register the inventory models with the Django admin site.
# This makes them accessible and manageable through the Django admin interface,
# which is useful for data entry, updates, and general database management.

# Register the Ingredient model.
admin.site.register(Ingredient)

# Register the InventoryBatch model.
admin.site.register(InventoryBatch)

# Register the StockTransaction model to view the history of stock movements.
admin.site.register(StockTransaction)

# Register the WasteLog model to keep track of wasted ingredients.
admin.site.register(WasteLog)

# Register the RecipeComponent model to manage the ingredients for each menu item.
admin.site.register(RecipeComponent)
