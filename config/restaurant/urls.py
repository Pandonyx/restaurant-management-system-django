from django.urls import path
from . import views

app_name = "restaurant"

urlpatterns = [
    path("menu/", views.menu_list, name="menu_list"),
    path("tables/", views.table_list, name="table_list"),
    path("tables/<int:table_id>/start/", views.start_order, name="start_order"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    path("orders/<int:order_id>/add/", views.add_to_order, name="add_to_order"),
    path("orders/<int:order_id>/close/", views.close_order, name="close_order"),
]
