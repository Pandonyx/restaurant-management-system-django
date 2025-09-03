from django.db.models import Count
from django.shortcuts import render
from .models import MenuItem, Table

# Create your views here.
def menu_list(request):
    items = MenuItem.objects.all()
    return render(request, "restaurant/menu_list.html", {"items": items})

def table_list(request):
    tables = Table.objects.all()
    return render(request, "restaurant/table_list.html", {"tables": tables})

def table_summary(request):
    summary = Table.objects.values("seats").annotate(total=Count("id")).order_by("seats")
    return render(request, "restaurant/table_summary.html", {"summary": summary})

