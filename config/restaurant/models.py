# Import necessary modules from Django
from django.db import models
from django.forms import ValidationError
from django.utils import timezone
from django.core.validators import MinValueValidator
from django.conf import settings
from simple_history.models import HistoricalRecords

# --- Multi-Tenant Models ---

class Restaurant(models.Model):
    """
    Represents a single restaurant tenant in the SaaS platform.
    """
    name = models.CharField(max_length=100)
    # The owner of the restaurant
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_restaurants")
    # Other restaurant-specific details can be added here (e.g., address, phone number, subscription plan)

    def __str__(self):
        return self.name

# --- Restaurant Models ---

class DietaryTag(models.Model):
    """
    Represents a dietary restriction or preference (e.g., 'Vegan', 'Gluten-Free').
    These tags can be associated with an order to alert the kitchen.
    Each restaurant manages its own set of dietary tags.
    """
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    name = models.CharField(max_length=80)

    class Meta:
        # Default ordering for querysets.
        ordering = ['name']
        # Ensures tag names are unique within a single restaurant.
        unique_together = [['restaurant', 'name']]

    def __str__(self):
        """String representation of the dietary tag."""
        return self.name

class Category(models.Model):
    """
    Represents a category for menu items, such as 'Appetizers', 'Main Courses', 'Desserts'.
    Each restaurant manages its own categories.
    """
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    name = models.CharField(max_length=100)

    class Meta:
        # Ensures category names are unique within a single restaurant.
        unique_together = [['restaurant', 'name']]
        verbose_name_plural = "Categories"

    def __str__(self):
        """String representation of the category."""
        return self.name

class MenuItem(models.Model):
    """
    Represents a single item on the restaurant's menu.
    """
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    name = models.CharField(max_length=150)
    # A menu item belongs to a category. PROTECT prevents deleting a category if it has items.
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='items')
    price = models.DecimalField(max_digits=6, decimal_places=2)
    MENU_TYPE_CHOICES = [
        ('in_place', 'In-Place Menu'),
        ('pickup_delivery', 'Pickup/Delivery Menu'),
        ('both', 'Both In-Place and Pickup/Delivery'),
    ]
    # Indicates whether the menu item is currently available and for which menu type.
    available = models.BooleanField(default=True)
    menu_type = models.CharField(max_length=20, choices=MENU_TYPE_CHOICES, default='both')

    def __str__(self):
        """String representation of the menu item, showing its name and price."""
        return f"{self.name} - {self.price}"

class Table(models.Model):
    """
    Represents a single table in the restaurant.
    """
    # Predefined choices for the number of seats at a table.
    SEAT_CHOICES = [
        (2, "2 seats"),
        (4, "4 seats"),
        (6, "6 seats"),
        (8, "8 seats"),
    ]
    
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    number = models.PositiveIntegerField()  # The unique number identifying the table within a restaurant.
    seats = models.PositiveIntegerField(choices=SEAT_CHOICES)  # The number of seats at the table.
    notes = models.CharField(max_length=200, blank=True)  # Optional notes about the table.
    
    class Meta:
        # Default ordering for querysets, by table number.
        ordering = ['number']
        # Ensures table numbers are unique within a single restaurant.
        unique_together = [['restaurant', 'number']]

    def __str__(self):
        """String representation of the table."""
        return f"Table {self.number} ({self.seats} seats)"
    
    def clean(self):
        """
        Custom model validation to enforce a business rule.
        This method is called before saving the model.
        """
        # Enforces a limit on the total number of tables in the restaurant.
        # This could be tied to a subscription plan in the future.
        MAX_TABLES = 20 
        if self.restaurant and self.restaurant.table_set.exclude(id=self.id).count() >= MAX_TABLES:
            raise ValidationError(f"Cannot have more than {MAX_TABLES} tables in the restaurant.")

class Order(models.Model):
    """
    Represents a customer's order, associated with a specific table.
    """
    # Constants for the order status.
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    STATUS_CHOICES = [
        (OPEN, "Open"),
        (CLOSED, "Closed"),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, default=1)
    # The staff member who created or last modified the order.
    # This links to the custom User model defined in settings.AUTH_USER_MODEL.
    placed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders_placed")
    # The table where the order was placed. PROTECT prevents deleting a table with open orders.
    table = models.ForeignKey(Table, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=OPEN)
    # Any dietary restrictions for the party at the table.
    dietary_tags = models.ManyToManyField(DietaryTag, blank=True)
    # Any special notes for the order (e.g., 'birthday celebration').
    special_notes = models.CharField(max_length=250, blank=True)
    # Timestamps for the order.
    created_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)

    history = HistoricalRecords()

    class Meta:
        # Default ordering for querysets, showing the most recent orders first.
        ordering = ['-created_at']

    def __str__(self):
        """String representation of the order."""
        return f"Order #{self.id} - Table {self.table.number} - {self.status}"

    @property
    def total(self):
        """Calculates the total price of the order by summing the line totals of all its items."""
        return sum(item.line_total for item in self.items.all())

class OrderItem(models.Model):
    """
    Represents a single item within an order, including its quantity.
    This is a line item on the order.
    """
    # The order this item belongs to. CASCADE means if the order is deleted, this item is also deleted.
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    # The menu item that was ordered. PROTECT prevents deleting a menu item that has been ordered.
    item = models.ForeignKey("MenuItem", on_delete=models.PROTECT)
    # The quantity of the menu item ordered. Must be at least 1.
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    # Any special notes for this specific dish (e.g., 'no onions').
    note = models.CharField(max_length=200, blank=True)

    history = HistoricalRecords()

    class Meta:
        # Ensures that each menu item can only appear once per order.
        # To change the quantity, the existing OrderItem should be updated.
        unique_together = [("order", "item")]

    def __str__(self):
        """String representation of the order item."""
        return f"{self.quantity} × {self.item.name}"

    @property
    def line_total(self):
        """Calculates the total price for this line item (item price * quantity)."""
        return self.item.price * self.quantity
