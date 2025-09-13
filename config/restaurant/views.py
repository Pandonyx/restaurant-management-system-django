# Import necessary modules from Django and other apps
from django.db.models import Count
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from .models import MenuItem, Order, Table, OrderItem
from .forms import AddToOrderForm
from django.utils import timezone
from inventory.services import InsufficientStock
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from datetime import timedelta
from decimal import Decimal

# --- View Functions ---

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.info(request, f"You are now logged in as {username}.")
                return redirect("restaurant:table_list")
            else:
                messages.error(request,"Invalid username or password.")
        else:
            messages.error(request,"Invalid username or password.")
    form = AuthenticationForm()
    return render(request=request, template_name="restaurant/login.html", context={"form":form})

@login_required
def menu_list(request, menu_type=None):
    """
    Displays the menu of the restaurant, filtered by menu_type.
    If menu_type is None, it defaults to showing items available for 'both' or 'in_place'.
    """
    restaurant_menu_items = MenuItem.objects.filter(restaurant=request.user.restaurant)

    if menu_type == 'in_place':
        items = restaurant_menu_items.filter(menu_type__in=['in_place', 'both'])
        menu_title = "In-Place Menu"
    elif menu_type == 'pickup_delivery':
        items = restaurant_menu_items.filter(menu_type__in=['pickup_delivery', 'both'])
        menu_title = "Pickup/Delivery Menu"
    else:
        # Default to in-place menu if no specific type is requested
        items = restaurant_menu_items.filter(menu_type__in=['in_place', 'both'])
        menu_title = "Menu" # Generic title if no specific type is requested or invalid type

    return render(request, "restaurant/menu_list.html", {"items": items, "menu_title": menu_title, "menu_type": menu_type})

@login_required
def in_place_menu_list(request):
    return menu_list(request, menu_type='in_place')

@login_required
def pickup_delivery_menu_list(request):
    return menu_list(request, menu_type='pickup_delivery')

@login_required
def table_list(request):
    """
    Displays a list of all tables, showing if each table has an open order.
    """
    rows = []
    for t in Table.objects.filter(restaurant=request.user.restaurant):
        # Find the first open order for the table, if any.
        open_order = t.orders.filter(status=Order.OPEN).first()
        rows.append((t, open_order))
    return render(request, "restaurant/table_list.html", {"rows": rows})

@login_required
def table_summary(request):
    """
    Provides a summary of tables, grouped by the number of seats.
    """
    summary = Table.objects.filter(restaurant=request.user.restaurant).values("seats").annotate(total=Count("id")).order_by("seats")
    return render(request, "restaurant/table_summary.html", {"summary": summary})

@login_required
def start_order(request, table_id):
    """
    Starts a new order for a given table. If the table already has an open order,
    it redirects to that order's detail page.
    """
    table = get_object_or_404(Table, pk=table_id, restaurant=request.user.restaurant)
    # Check if there's already an open order for this table.
    existing_order = table.orders.filter(status=Order.OPEN).first()
    if existing_order:
        messages.info(request, f"Table {table.number} already has an open order.")
        return redirect("restaurant:order_detail", order_id=existing_order.id)

    # If no open order exists, create a new one.
    order = Order.objects.create(table=table, restaurant=request.user.restaurant)
    messages.success(request, f"Started order #{order.id} for Table {table.number}.")
    return redirect("restaurant:order_detail", order_id=order.id)

@login_required
def order_detail(request, order_id):
    """
    Displays the details of a specific order, including all its items.
    Also displays a form to add new items to the order.
    """
    order = get_object_or_404(Order, pk=order_id, restaurant=request.user.restaurant)
    form = AddToOrderForm()
    return render(request, "restaurant/order_detail.html", {"order": order, "form": form})

@login_required
def add_to_order(request, order_id):
    """
    Handles the submission of the 'Add to Order' form.
    Adds a new item to the order or increases the quantity if the item is already in the order.
    """
    order = get_object_or_404(Order, pk=order_id, status=Order.OPEN, restaurant=request.user.restaurant)
    if request.method == "POST":
        form = AddToOrderForm(request.POST)
        if form.is_valid():
            item = form.cleaned_data["item"]
            quantity = form.cleaned_data["quantity"]
            
            # 'get_or_create' attempts to find an OrderItem or creates a new one.
            order_item, created = OrderItem.objects.get_or_create(
                order=order, item=item, defaults={"quantity": quantity}
            )
            
            # If the item was already in the order, just increase the quantity.
            if not created:
                order_item.quantity += quantity
                order_item.save()
                
            messages.success(request, f"Added {quantity} × {item.name}")
            
            # The inventory consumption is handled by a signal (in kitchen/signals.py).
            # However, if you needed to handle quantity increases for existing items
            # separately, you might call a service function here.
            try:
                pass # Consumption logic is in the signal
            except InsufficientStock as e:
                messages.error(request, str(e))
        
    return redirect("restaurant:order_detail", order_id=order.id)

@login_required
def close_order(request, order_id):
    """
    Closes an open order, marking it as 'CLOSED' and recording the closing time.
    """
    order = get_object_or_404(Order, pk=order_id, status=Order.OPEN, restaurant=request.user.restaurant)
    order.status = Order.CLOSED
    order.closed_at = timezone.now()
    order.save()
    messages.success(request, f"Closed order #{order.id}. Total: {order.total}")
    return redirect("restaurant:table_list")

@login_required
def revenue_report(request):
    """
    Displays daily, weekly, and monthly revenue reports for the restaurant.
    """
    restaurant = request.user.restaurant
    today = timezone.localdate()

    # Daily Revenue
    daily_orders = Order.objects.filter(
        restaurant=restaurant,
        status=Order.CLOSED,
        closed_at__date=today
    )
    daily_revenue = sum(order.total for order in daily_orders)

    # Weekly Revenue (last 7 days)
    week_ago = today - timedelta(days=7)
    weekly_orders = Order.objects.filter(
        restaurant=restaurant,
        status=Order.CLOSED,
        closed_at__date__gte=week_ago,
        closed_at__date__lte=today
    )
    weekly_revenue = sum(order.total for order in weekly_orders)

    # Monthly Revenue (current month)
    monthly_orders = Order.objects.filter(
        restaurant=restaurant,
        status=Order.CLOSED,
        closed_at__date__year=today.year,
        closed_at__date__month=today.month
    )
    monthly_revenue = sum(order.total for order in monthly_orders)

    context = {
        "daily_revenue": daily_revenue,
        "weekly_revenue": weekly_revenue,
        "monthly_revenue": monthly_revenue,
        "today": today,
    }
    return render(request, "restaurant/revenue_report.html", context)