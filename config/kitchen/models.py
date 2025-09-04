from django.db import models
from django.utils import timezone
from restaurant.models import OrderItem

class KitchenTicket(models.Model):
    PENDING, COOKING, READY = 'PENDING','COOKING','READY'
    STATUSES = [(PENDING,'Pending'),(COOKING,'Cooking'),(READY,'Ready')]

    order_item = models.OneToOneField(OrderItem, on_delete=models.CASCADE, related_name='ticket')
    status = models.CharField(max_length=10, choices=STATUSES, default=PENDING)
    priority = models.PositiveIntegerField(default=3)  # 1=high, 5=low
    created_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        oi = self.order_item
        return f"{oi.quantity}x {oi.item.name} for T{oi.order.table.number} [{self.status}]"

    @property
    def table_number(self):
        return self.order_item.order.table.number

    @property
    def dietary_labels(self):
        return [t.name for t in self.order_item.order.dietary_tags.all()]

