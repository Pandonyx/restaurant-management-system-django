# Import necessary modules from Django
from django.urls import path
from . import views

# --- URL Configuration ---

# This line sets the namespace for the app's URLs.
# This is useful for avoiding URL name collisions between different apps in a project.
# For example, you can refer to the 'ingredients' URL as 'inventory:ingredients'.
app_name = "inventory"

# This list defines the URL patterns for the inventory app.
# Each path maps a URL to a specific view function.
urlpatterns = [
    # The root URL of the inventory app (e.g., /inventory/).
    # This maps to the 'ingredients' view, which displays a list of all ingredients.
    path("", views.ingredients, name="ingredients"),
    
    # The URL for receiving new inventory (e.g., /inventory/receive/).
    # This maps to the 'receive' view, which handles the form for adding new batches.
    path("receive/", views.receive, name="receive"),
    
    # The URL for logging waste (e.g., /inventory/waste/).
    # This maps to the 'waste' view, which handles the form for logging wasted items.
    path("waste/", views.waste, name="waste"),
]
