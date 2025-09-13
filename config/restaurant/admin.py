# Import necessary modules from Django
from django.contrib import admin
from .models import Category, MenuItem, Table, Order, OrderItem, DietaryTag, Restaurant

# --- Admin Site Registrations and Customizations ---

# Register the DietaryTag model with the admin site.
admin.site.register(DietaryTag)
admin.site.register(Restaurant)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Customizes the admin interface for the Category model.
    """
    # Adds a search bar to the admin list view to search for categories by name.
    search_fields = ["name"]

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    """
    Customizes the admin interface for the MenuItem model.
    """
    # Specifies the columns to display in the menu item list view.
    list_display = ("name", "category", "price", "available")
    # Adds filters to the sidebar to filter menu items by category and availability.
    list_filter = ("category", "available")
    # Adds a search bar to search for menu items.
    search_fields = ("name", "category__name")

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    """
    Customizes the admin interface for the Table model.
    """
    # Specifies the columns to display in the table list view.
    list_display = ("number", "seats")
    # Adds a filter for the number of seats.
    list_filter = ("seats",)

class OrderItemInline(admin.TabularInline):
    """
    Defines an inline editor for OrderItems.
    This allows OrderItems to be created and edited directly within the Order admin page.
    """
    model = OrderItem
    # 'extra' controls how many empty forms for new OrderItems are displayed.
    extra = 1
    # Makes the menu item field a searchable dropdown for better usability.
    autocomplete_fields = ['item']
    # history_list_display = ["item", "quantity"] # This is not needed here

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Customizes the admin interface for the Order model.
    """
    # Specifies the columns to display in the order list view.
    list_display = ("id", "table", "status", "created_at", "closed_at")
    # Adds filters for status and creation date.
    list_filter = ("status", "created_at")
    # Includes the OrderItemInline editor on the Order change page.
    inlines = [OrderItemInline]
    # Makes the dietary tags field a more user-friendly multiple-choice widget.
    filter_horizontal = ('dietary_tags',)
    # history_list_display = ["status", "placed_by", "table"] # This is not needed here
