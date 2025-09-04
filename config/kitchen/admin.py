from django.contrib import admin
from .models import KitchenTicket

@admin.register(KitchenTicket)
class KitchenTicketAdmin(admin.ModelAdmin):
    list_display = ('order_item','status','priority','created_at')
    list_filter = ('status',)
