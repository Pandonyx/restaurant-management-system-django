# Import the necessary module from Django
from django.apps import AppConfig

# --- App Configuration ---

# This class defines the configuration for the 'restaurant' Django app.
class RestaurantConfig(AppConfig):
    # Specifies the default type for auto-created primary key fields.
    default_auto_field = 'django.db.models.BigAutoField'
    
    # The name of the app.
    name = 'restaurant'
