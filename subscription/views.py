from django.shortcuts import render
from models.models import Plan
from .stripe_subscription import create_checkout_session
# Create your views here.
def CreateSubscription(request,id):
    sub = Plan.objects.get(id=id)

    c = create_checkout_session(sub,"http://127.0.0.1:8000/",1)

    return render(request,
                  "subscription.html",{"sub":sub})
def CreatePricing(request):
    from models.models import Plan



    print("Plans created:", Plan.objects.count())
    return render(request,"pricing.html",{"plans":Plan.objects.all()})