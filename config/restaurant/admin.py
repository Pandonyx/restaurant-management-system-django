from django.contrib import admin
from .models import Category, MenuItem, Table, Order, OrderItem

# Register your models here.
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "available")
    list_filter = ("category", "available")

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ("number", "seats")

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "table", "status", "created_at", "closed_at")
    list_filter = ("status", "created_at")
    inlines = [OrderItemInline]