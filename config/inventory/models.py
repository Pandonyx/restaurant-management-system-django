# Import necessary modules from Django and Python
from decimal import Decimal
from django.db import models
from django.utils import timezone
from restaurant.models import Restaurant

# --- Core Inventory Models ---

class Ingredient(models.Model):
    """
    Represents a single raw ingredient used in the restaurant.
    e.g., Flour, Sugar, Salt, Chicken Breast, etc.
    Each ingredient is specific to a restaurant.
    """
    # Foreign key to the Restaurant model to ensure data isolation between tenants.
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    # The name of the ingredient, which must be unique within a restaurant.
    name = models.CharField(max_length=120)
    # Constants for base unit choices, making the code more readable and less prone to errors.
    UNIT_GRAM = 'g'
    UNIT_ML   = 'ml'
    UNIT_PCS  = 'pcs'
    UNIT_CHOICES = [(UNIT_GRAM,'gram'), (UNIT_ML,'milliliter'), (UNIT_PCS,'piece')]
    # The base unit of measurement for this ingredient (e.g., grams, milliliters, pieces).
    base_unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default=UNIT_GRAM)
    # The threshold at which the ingredient is considered "low stock".
    low_stock_threshold = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.0'))

    class Meta:
        # Default ordering for querysets, sorting ingredients by name.
        ordering = ['name']
        # Ensures that the ingredient name is unique within each restaurant.
        unique_together = [['restaurant', 'name']]

    def __str__(self):
        """String representation of the ingredient, used in the Django admin and other places."""
        return self.name

    def available_quantity(self):
        """Calculates the total available quantity of this ingredient from all batches."""
        # Aggregates the sum of 'quantity_remaining' from all related InventoryBatch objects.
        agg = self.batches.filter(quantity_remaining__gt=0).aggregate(total=models.Sum('quantity_remaining'))
        # Returns the total, or Decimal('0') if there is no stock.
        return agg['total'] or Decimal('0')

class InventoryBatch(models.Model):
    """
    Represents a specific batch of an ingredient that was received.
    This allows for tracking of stock by purchase date, expiry, and cost.
    Each batch is specific to a restaurant.
    """
    # Foreign key to the Restaurant model to ensure data isolation between tenants.
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    # Foreign key to the Ingredient model, with a related name for easier access from Ingredient.
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE, related_name='batches')
    # An optional code to identify the batch (e.g., from a supplier).
    batch_code = models.CharField(max_length=60, blank=True)
    # The timestamp when the batch was received.
    received_at = models.DateTimeField(default=timezone.now)
    # The expiry date of the batch, which can be null.
    expiry_date = models.DateField(null=True, blank=True)
    # The initial quantity of the ingredient received in this batch.
    quantity_received = models.DecimalField(max_digits=12, decimal_places=2)
    # The quantity of the ingredient remaining in this batch.
    quantity_remaining = models.DecimalField(max_digits=12, decimal_places=2)
    # The cost per base unit for this batch.
    unit_cost = models.DecimalField(max_digits=10, decimal_places=4)

    class Meta:
        # Default ordering for querysets, sorting batches by received date.
        ordering = ['received_at']

    def __str__(self):
        """String representation of the batch, showing ingredient name, ID, and remaining/received quantity."""
        return f"{self.ingredient.name} batch {self.id} ({self.quantity_remaining}/{self.quantity_received})"

class StockTransaction(models.Model):
    """
    Records every movement of stock (purchase, sale, waste).
    This provides a detailed audit trail for inventory changes.
    Each transaction is specific to a restaurant.
    """
    # Foreign key to the Restaurant model to ensure data isolation between tenants.
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    # The ingredient involved in the transaction.
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    # The specific batch the transaction is associated with (can be null).
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True)
    # Constants for the kind of transaction.
    PURCHASE, SALE_CONSUME, WASTE = 'PURCHASE','SALE','WASTE'
    KIND_CHOICES = [(PURCHASE,'Purchase'), (SALE_CONSUME,'Sale consumption'), (WASTE,'Waste')]
    # The type of transaction (e.g., 'PURCHASE', 'SALE', 'WASTE').
    kind = models.CharField(max_length=12, choices=KIND_CHOICES)
    # The quantity of the ingredient moved. Can be negative for outflows (sale, waste).
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    # A snapshot of the unit cost at the time of the transaction.
    unit_cost = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    # An optional reason for the transaction.
    reason = models.CharField(max_length=180, blank=True)
    # The timestamp when the transaction was created.
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        # Default ordering for querysets, showing the most recent transactions first.
        ordering = ['-created_at']

class WasteLog(models.Model):
    """
    Specifically logs instances of ingredient waste.
    Each waste log is specific to a restaurant.
    """
    # Foreign key to the Restaurant model to ensure data isolation between tenants.
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    # The ingredient that was wasted.
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    # The batch the wasted ingredient came from (can be null).
    batch = models.ForeignKey(InventoryBatch, on_delete=models.SET_NULL, null=True, blank=True)
    # The quantity of the ingredient wasted, in base units.
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    # Constants for predefined reasons for waste.
    EXPIRED, STORAGE, EQUIPMENT, PREP_ERROR, BURNT, OTHER = 'EXPIRED','STORAGE','EQUIPMENT','PREP','BURNT','OTHER'
    REASONS = [(EXPIRED,'Expired'),(STORAGE,'Mis-storage'),(EQUIPMENT,'Equipment failure'),(PREP_ERROR,'Prep error'),(BURNT,'Burnt'),(OTHER,'Other')]
    # The reason for the waste, chosen from the predefined list.
    reason = models.CharField(max_length=20, choices=REASONS)
    # An optional note with more details about the waste.
    note = models.CharField(max_length=200, blank=True)
    # The timestamp when the waste was logged.
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        # Default ordering for querysets, showing the most recent waste logs first.
        ordering = ['-created_at']


# --- Recipes (link MenuItem -> Ingredients) ---
# Import MenuItem model from the restaurant app to establish a relationship.
from restaurant.models import MenuItem

class RecipeComponent(models.Model):
    """
    Links a MenuItem to the Ingredients required to make it.
    This forms the recipe for each menu item.
    The recipe is implicitly tied to a restaurant via the MenuItem.
    """
    # The menu item this recipe component belongs to.
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name='recipe_components')
    # The ingredient used in this recipe component. on_delete=models.PROTECT prevents deleting an ingredient that is part of a recipe.
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT, related_name='used_in')
    # The quantity of the ingredient (in its base unit) required for one unit of the menu item.
    quantity_per_unit = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        # Ensures that each ingredient can only be added once to a menu item's recipe.
        unique_together = [('menu_item','ingredient')]
        # Default ordering for querysets.
        ordering = ['menu_item__name', 'ingredient__name']

    def __str__(self):
        """String representation showing the menu item, quantity, and ingredient."""
        return f"{self.menu_item.name}: {self.quantity_per_unit} {self.ingredient.base_unit} {self.ingredient.name}"
