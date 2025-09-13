# Import the necessary module from Django
from django.apps import AppConfig

# --- App Configuration ---

# This class defines the configuration for the 'inventory' Django app.
# Django uses this configuration to manage the app's behavior and settings.
class InventoryConfig(AppConfig):
    # Specifies the default type for auto-created primary key fields.
    # 'BigAutoField' is a 64-bit integer, which is suitable for large databases.
    default_auto_field = 'django.db.models.BigAutoField'
    
    # The name of the app. This is used by Django to identify the app.
    name = 'inventory'
