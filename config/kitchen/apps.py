# Import the necessary module from Django
from django.apps import AppConfig

# --- App Configuration ---

# This class defines the configuration for the 'kitchen' Django app.
class KitchenConfig(AppConfig):
    # Specifies the default type for auto-created primary key fields.
    default_auto_field = 'django.db.models.BigAutoField'
    
    # The name of the app.
    name = 'kitchen'

    def ready(self):
        """
        This method is called when the app is ready.
        It's the recommended place to import and connect signals.
        """
        # Importing the signals module ensures that the signal handlers are registered.
        from . import signals
