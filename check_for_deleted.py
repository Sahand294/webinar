from models.models import Subscription,Webinar,Ticket
from django.utils import timezone
def check_for_subscription():
    Subscription.objects.filter(current_period_end__lt=timezone.now(),cancel_at_period_end=True).exclude(status="Ended",cancel_at_period_end=False).update(status="Ended")

def check_for_webinar():
    Webinar.objects.filter(
        type="public",
        ticket_expiration__lt=timezone.now()
    ).update(type="private")
    w = Webinar.objects.filter(type="public",hosted_at__lt=timezone.now())
    Ticket.objects.filter(webinar_id__in=w).update(webinar_hosted=True)
def both():
    # pass
    check_for_webinar()
    check_for_subscription()