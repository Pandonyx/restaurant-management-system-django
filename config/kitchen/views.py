from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import KitchenTicket

def board(request):
    qs = KitchenTicket.objects.select_related(
        "order_item__order__table", "order_item__item"
    ).all()

    pending = [t for t in qs if t.status == KitchenTicket.PENDING]
    cooking = [t for t in qs if t.status == KitchenTicket.COOKING]
    ready   = [t for t in qs if t.status == KitchenTicket.READY]

    return render(request, "kitchen/board.html", {
        "pending": pending, "cooking": cooking, "ready": ready
    })

def set_status(request, ticket_id, to):
    ticket = get_object_or_404(KitchenTicket, pk=ticket_id)
    allowed = {KitchenTicket.PENDING, KitchenTicket.COOKING, KitchenTicket.READY}
    if to not in allowed:
        messages.error(request, "Invalid status.")
        return redirect("kitchen:board")
    ticket.status = to
    if to == KitchenTicket.COOKING and not ticket.started_at:
        from django.utils import timezone
        ticket.started_at = timezone.now()
    if to == KitchenTicket.READY and not ticket.finished_at:
        from django.utils import timezone
        ticket.finished_at = timezone.now()
    ticket.save()
    return redirect("kitchen:board")
