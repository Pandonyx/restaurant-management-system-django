from django.contrib import admin
from .models import Ingredient, InventoryBatch, StockTransaction, WasteLog, RecipeComponent

admin.site.register(Ingredient)
admin.site.register(InventoryBatch)
admin.site.register(StockTransaction)
admin.site.register(WasteLog)
admin.site.register(RecipeComponent)
