from django.db.models import Count
from django.contrib import messages
from django.shortcuts import render,  get_object_or_404, redirect
from .models import MenuItem,Order, Table,OrderItem, MenuItem
from .forms import AddToOrderForm
from django.utils import timezone
from inventory.services import InsufficientStock

# Create your views here.
def menu_list(request):
    items = MenuItem.objects.all()
    return render(request, "restaurant/menu_list.html", {"items": items})

def table_list(request):
    rows = []
    for t in Table.objects.all():
        open_order = t.orders.filter(status=Order.OPEN).first()
        rows.append((t, open_order))
    return render(request, "restaurant/table_list.html", {"rows": rows})

def table_summary(request):
    summary = Table.objects.values("seats").annotate(total=Count("id")).order_by("seats")
    return render(request, "restaurant/table_summary.html", {"summary": summary})

def start_order(request, table_id):
    table = get_object_or_404(Table, pk=table_id)
    existing = table.orders.filter(status=Order.OPEN).first()
    if existing:
        messages.info(request, f"Table {table.number} already has an open order.")
        return redirect("order_detail", order_id=existing.id)

    order = Order.objects.create(table=table)
    messages.success(request, f"Started order #{order.id} for Table {table.number}.")
    return redirect("order_detail", order_id=order.id)

def order_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    form = AddToOrderForm()
    return render(request, "restaurant/order_detail.html", {"order": order, "form": form})


def add_to_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id, status=Order.OPEN)
    if request.method == "POST":
        form = AddToOrderForm(request.POST)
        if form.is_valid():
            item = form.cleaned_data["item"]
            qty = form.cleaned_data["quantity"]
            oi, created = OrderItem.objects.get_or_create(order=order, item=item, defaults={"quantity": qty})
            if not created:
                oi.quantity += qty
                oi.save()
            messages.success(request, f"Added {qty} × {item.name}")
        try:
        # no-op if ticket/consumption handled by signal on create;
        # but if you support quantity increases on existing OI, you may call a "consume delta" service here.
            pass
        except InsufficientStock as e:
            messages.error(request, str(e))
        
    return redirect("order_detail", order_id=order.id)


    return redirect("order_detail", order_id=order.id)

def close_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id, status=Order.OPEN)
    order.status = Order.CLOSED
    order.closed_at = timezone.now()
    order.save()
    messages.success(request, f"Closed order #{order.id}. Total: {order.total}")
    return redirect("table_list")
