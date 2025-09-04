from django.urls import path
from . import views

app_name = "kitchen"

urlpatterns = [
    path("", views.board, name="board"),
    path("ticket/<int:ticket_id>/status/<str:to>/", views.set_status, name="set_status"),
]
