from decimal import Decimal
from django.db import models
from django.utils import timezone

class Ingredient(models.Model):
    UNIT_GRAM = 'g'
    UNIT_ML   = 'ml'
    UNIT_PCS  = 'pcs'
    UNIT_CHOICES = [(UNIT_GRAM,'gram'), (UNIT_ML,'milliliter'), (UNIT_PCS,'piece')]

    name = models.CharField(max_length=120, unique=True)
    base_unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default=UNIT_GRAM)
    low_stock_threshold = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.0'))

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def available_quantity(self):
        agg = self.batches.filter(quantity_remaining__gt=0).aggregate(total=models.Sum('quantity_remaining'))
        return agg['total'] or Decimal('0')

class InventoryBatch(models.Model):
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE, related_name='batches')
    batch_code = models.CharField(max_length=60, blank=True)
    received_at = models.DateTimeField(default=timezone.now)
    expiry_date = models.DateField(null=True, blank=True)
    quantity_received = models.DecimalField(max_digits=12, decimal_places=2)
    quantity_remaining = models.DecimalField(max_digits=12, decimal_places=2)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=4)  # cost per base unit

    class Meta:
        ordering = ['received_at']

    def __str__(self):
        return f"{self.ingredient.name} batch {self.id} ({self.quantity_remaining}/{self.quantity_received})"

class StockTransaction(models.Model):
    """Every movement of stock (purchase +, sale -, waste -)."""
    PURCHASE, SALE_CONSUME, WASTE = 'PURCHASE','SALE','WASTE'
    KIND_CHOICES = [(PURCHASE,'Purchase'), (SALE_CONSUME,'Sale consumption'), (WASTE,'Waste')]

    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True)
    kind = models.CharField(max_length=12, choices=KIND_CHOICES)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)  # negative for outflow
    unit_cost = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)  # snapshot
    reason = models.CharField(max_length=180, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

class WasteLog(models.Model):
    EXPIRED, STORAGE, EQUIPMENT, PREP_ERROR, BURNT, OTHER = 'EXPIRED','STORAGE','EQUIPMENT','PREP','BURNT','OTHER'
    REASONS = [(EXPIRED,'Expired'),(STORAGE,'Mis-storage'),(EQUIPMENT,'Equipment failure'),(PREP_ERROR,'Prep error'),(BURNT,'Burnt'),(OTHER,'Other')]

    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)  # in base units
    reason = models.CharField(max_length=20, choices=REASONS)
    note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

# --- Recipes (link MenuItem -> Ingredients) ---
from restaurant.models import MenuItem  # cross-app import is fine

class RecipeComponent(models.Model):
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name='recipe_components')
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT, related_name='used_in')
    quantity_per_unit = models.DecimalField(max_digits=12, decimal_places=2)  # base units per one menu item portion

    class Meta:
        unique_together = [('menu_item','ingredient')]
        ordering = ['menu_item__name', 'ingredient__name']

    def __str__(self):
        return f"{self.menu_item.name}: {self.quantity_per_unit} {self.ingredient.base_unit} {self.ingredient.name}"
