"""
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# Import necessary modules
# Imports necessary modules
from django.contrib import admin
from django.urls import path, include
# Defines the URL patterns for the project

# Defines the URL patterns for the project
urlpatterns = [
    # Admin site URL
    path('admin/', admin.site.urls),
    # Includes the URL patterns from the 'restaurant' app
    path("", include("restaurant.urls", namespace="restaurant")),
    path("kitchen/", include("kitchen.urls", namespace="kitchen")),
        path("inventory/", include("inventory.urls", namespace="inventory")),
    path("api/accounts/", include("accounts.api_urls")),
]

