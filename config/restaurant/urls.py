# Import necessary modules from Django
from django.urls import path
from . import views

# --- URL Configuration ---

# Set the namespace for the app's URLs.
app_name = "restaurant"

# Define the URL patterns for the restaurant app.
urlpatterns = [
    # URL for the login page.
    path("login/", views.login_view, name="login"),
    
    # URL for displaying the menu.
    path("menu/", views.menu_list, name="menu_list"),
    path("menu/in-place/", views.in_place_menu_list, name="in_place_menu_list"),
    path("menu/pickup-delivery/", views.pickup_delivery_menu_list, name="pickup_delivery_menu_list"),
    
    # URL for displaying the list of tables.
    path("tables/", views.table_list, name="table_list"),
    
    # URL to start a new order for a specific table.
    path("tables/<int:table_id>/start/", views.start_order, name="start_order"),
    
    # URL to view the details of a specific order.
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    
    # URL to add an item to an existing order.
    path("orders/<int:order_id>/add/", views.add_to_order, name="add_to_order"),
    
    # URL to close an order.
    path("orders/<int:order_id>/close/", views.close_order, name="close_order"),

    # URL for revenue reports.
    path("reports/revenue/", views.revenue_report, name="revenue_report"),
]