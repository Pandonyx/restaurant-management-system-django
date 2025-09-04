from django.db.models.signals import post_save
from django.dispatch import receiver
from restaurant.models import OrderItem
from .models import KitchenTicket
from inventory.services import consume_for_order_item, InsufficientStock

@receiver(post_save, sender=OrderItem)
def create_ticket_and_consume(sender, instance: OrderItem, created, **kwargs):
    # Ensure kitchen ticket exists
    KitchenTicket.objects.get_or_create(order_item=instance)

    # Consume inventory when created OR quantity increased
    # (For simplicity: always consume current "needed" minus what was previously consumed.
    # MVP: if we only create items and never decrease quantity, we can simply consume on create.)
    if created:
        try:
            consume_for_order_item(instance)
        except InsufficientStock as e:
            # Roll back by raising, or mark order item note/status — here we just raise
            raise
