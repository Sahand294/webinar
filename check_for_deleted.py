from models.models import Subscription,Webinar
from django.utils import timezone
def check_for_subscription():
    subscription = Subscription.objects.all()
    for i in subscription:
        if i.status != "Ended":
            if i.cancel_at_period_end == True:
                if i.current_period_end < timezone.now():
                    i.status = "Ended"
                    i.save()
def check_for_webinar():
    webinar = Webinar.objects.all()
    for i in webinar:
        if i.type == "public":
            if i.ticket_expiration < timezone.now():
                i.type = "private"
                i.save()
def both():
    # pass
    check_for_webinar()
    check_for_subscription()