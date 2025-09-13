# Import necessary modules from Django
from django.urls import path
from . import views

# --- URL Configuration ---

# Set the namespace for the app's URLs to avoid name collisions.
app_name = "kitchen"

# Define the URL patterns for the kitchen app.
urlpatterns = [
    # The root URL of the kitchen app (e.g., /kitchen/).
    # This maps to the 'board' view, which displays the main kitchen dashboard.
    path("", views.board, name="board"),
    
    # This URL is for updating the status of a kitchen ticket.
    # It captures the ticket's ID and the new status from the URL.
    # For example: /kitchen/ticket/123/status/COOKING/
    path("ticket/<int:ticket_id>/status/<str:to>/", views.set_status, name="set_status"),
]
