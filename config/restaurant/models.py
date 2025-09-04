from django.db import models
from django.forms import ValidationError
from django.utils import timezone
from django.core.validators import MinValueValidator

# Create your models here.
class DietaryTag(models.Model):
    """Predefined restrictions to standardize the data (no peanuts, gluten-free, vegan...)."""
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

# MenuItem model to represent items in the restaurant menu
class MenuItem(models.Model):
    
    name = models.CharField(max_length=150)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='items')
    price = models.DecimalField(max_digits=6, decimal_places=2)
    available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.price}"

class Table(models.Model):
    SEAT_CHOICES = [
        (2, "2 seats"),
        (4, "4 seats"),
        (6, "6 seats"),
        (8, "8 seats"),
    ]
        
    number = models.PositiveIntegerField(unique=True)   # table number
    seats = models.PositiveIntegerField(choices=SEAT_CHOICES)      # number of seats
    notes = models.CharField(max_length=200, blank=True)
    
    class Meta:
        ordering = ['number']

    def __str__(self):
        return f"Table {self.number} ({self.seats} seats)"
    
    def clean(self):
        # Business rule: prevent more than X tables total
        MAX_TABLES = 20  # adjust to your restaurant
        if Table.objects.exclude(id=self.id).count() >= MAX_TABLES:
            raise ValidationError(f"Cannot have more than {MAX_TABLES} tables in the restaurant.")

class Order(models.Model):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    STATUS_CHOICES = [
        (OPEN, "Open"),
        (CLOSED, "Closed"),
    ]

    table = models.ForeignKey(Table, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=OPEN)
    dietary_tags = models.ManyToManyField(DietaryTag, blank=True)  # per-party restrictions
    special_notes = models.CharField(max_length=250, blank=True)   # e.g. birthday, allergy detail
    created_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.id} - Table {self.table.number} - {self.status}"

    @property
    def total(self):
        return sum(item.line_total for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    item = models.ForeignKey("MenuItem", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    note = models.CharField(max_length=200, blank=True)  # per-dish customization

    class Meta:
        unique_together = [("order", "item")]

    def __str__(self):
        return f"{self.quantity} × {self.item.name}"

    @property
    def line_total(self):
        return self.item.price * self.quantity