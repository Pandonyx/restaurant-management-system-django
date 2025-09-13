"""
For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

# Import the function to get the WSGI application
from django.core.wsgi import get_wsgi_application

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Get the WSGI application instance
# Retrieves the WSGI application, essential for serving Django via WSGI servers.
application = get_wsgi_application()
