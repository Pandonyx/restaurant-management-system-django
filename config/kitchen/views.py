# Import necessary modules from Django
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import KitchenTicket
from django.utils import timezone
from django.contrib.auth.decorators import login_required

# --- View Functions ---

@login_required
def board(request):
    """
    Displays the main kitchen board, which is divided into columns for
    'Pending', 'Cooking', and 'Ready' tickets.
    """
    # Retrieve all kitchen tickets and pre-fetch related data to avoid extra database queries.
    # 'select_related' is used for foreign key and one-to-one relationships.
    qs = KitchenTicket.objects.filter(restaurant=request.user.restaurant).select_related(
        "order_item__order__table", "order_item__item"
    ).all()

    # Separate the tickets into lists based on their status.
    pending = [t for t in qs if t.status == KitchenTicket.PENDING]
    cooking = [t for t in qs if t.status == KitchenTicket.COOKING]
    ready   = [t for t in qs if t.status == KitchenTicket.READY]

    # Render the kitchen board template with the ticket lists.
    return render(request, "kitchen/board.html", {
        "pending": pending, "cooking": cooking, "ready": ready
    })

@login_required
def set_status(request, ticket_id, to):
    """
    Updates the status of a specific kitchen ticket.
    This view is typically called from buttons on the kitchen board.
    """
    # Retrieve the specified ticket or return a 404 error if it doesn't exist.
    ticket = get_object_or_404(KitchenTicket, pk=ticket_id, restaurant=request.user.restaurant)
    
    # Define the set of allowed statuses to prevent arbitrary status changes.
    allowed_statuses = {KitchenTicket.PENDING, KitchenTicket.COOKING, KitchenTicket.READY}
    
    # If the requested status is not valid, show an error message and redirect.
    if to not in allowed_statuses:
        messages.error(request, "Invalid status.")
        return redirect("kitchen:board")
        
    # Update the ticket's status.
    ticket.status = to
    
    # If the ticket is moved to 'Cooking' and hasn't been started yet,
    # set the 'started_at' timestamp.
    if to == KitchenTicket.COOKING and not ticket.started_at:
        ticket.started_at = timezone.now()
        
    # If the ticket is moved to 'Ready' and hasn't been finished yet,
    # set the 'finished_at' timestamp.
    if to == KitchenTicket.READY and not ticket.finished_at:
        ticket.finished_at = timezone.now()
        
    # Save the changes to the ticket.
    ticket.save()
    
    # Redirect back to the main kitchen board.
    return redirect("kitchen:board")