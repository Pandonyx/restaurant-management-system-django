from django.urls import path
from . import views

app_name = "inventory"

urlpatterns = [
    path("", views.ingredients, name="ingredients"),
    path("receive/", views.receive, name="receive"),
    path("waste/", views.waste, name="waste"),
]
